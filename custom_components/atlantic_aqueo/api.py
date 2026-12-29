"""Small asynchronous Magellan client. Only individual Aquéo devices can be targeted."""

from __future__ import annotations

import asyncio
import math
import time
from dataclasses import dataclass
from typing import Any

import aiohttp
from pyoverkiz.const import COZYTOUCH_ATLANTIC_API, COZYTOUCH_CLIENT_ID

from .const import MODE_FLAGS, MODEL_ID, MODES, TITLE
from .schedule import day_slots, editable, encode_day


class CloudError(Exception):
    """No reliable response from Cozytouch."""


class LoginError(CloudError):
    """Credentials were rejected."""


class Busy(CloudError):
    """Rate limit exceeded."""


def number(value: Any) -> float | None:
    if isinstance(value, bool):
        return None
    try:
        n = float(value)
    except (ValueError, TypeError, OverflowError):
        return None
    return n if math.isfinite(n) else None


def flag(value: Any) -> bool | None:
    return {"true": True, "false": False, "1": True, "0": False}.get(str(value).lower())


@dataclass(frozen=True)
class Tank:
    uid: int
    name: str
    online: bool | None
    caps: dict[int, Any]

    @property
    def modes(self) -> dict[int, str]:
        mask = number(self.caps.get(105011))
        if 105011 not in self.caps:
            return MODES.copy()
        if mask is None or not mask.is_integer() or mask <= 0:
            return {}
        return {k: v for k, v in MODES.items() if int(mask) & MODE_FLAGS[k]}

    @property
    def limits(self):
        low = number(self.caps.get(253, 50))
        high = number(self.caps.get(252, 65))
        if low is None or high is None or low > 65 or high < 50 or low > high:
            return None
        bounds = max(50, math.ceil(low)), min(65, math.floor(high))
        return bounds if bounds[0] < bounds[1] else None

    @property
    def adjustable(self):
        return (
            self.online is True
            and number(self.caps.get(87)) == 0
            and 0 in self.modes
            and self.limits is not None
            and number(self.caps.get(231)) is not None
        )

    def accepts(self, cap: int, value: str) -> bool:
        if self.online is False or cap not in self.caps:
            return False
        if cap == 231:
            return self.adjustable and value in {
                str(n) for n in range(self.limits[0], self.limits[1] + 1)
            }
        if cap == 165:
            return str(self.caps[cap]) in ("0", "1") and value in ("0", "1")
        if cap == 87:
            return number(self.caps[cap]) in self.modes and value in {
                str(k) for k in self.modes
            }
        return False


def discover(payload: Any) -> dict[int, Tank]:
    """Filter before retaining any account data. Never match by user-defined name."""
    if not isinstance(payload, list):
        raise CloudError
    found = {}
    for site in payload:
        if not isinstance(site, dict) or not isinstance(site.get("devices"), list):
            raise CloudError
        for dev in site["devices"]:
            if not isinstance(dev, dict) or str(dev.get("modelId")) != str(MODEL_ID):
                continue
            uid = str(dev.get("deviceId"))
            if not uid.isdecimal() or not 0 < len(uid) < 21 or int(uid) <= 0:
                continue
            raw = dev.get("capabilities") or []
            if not isinstance(raw, list) or int(uid) in found:
                raise CloudError
            caps = {}
            for item in raw:
                if isinstance(item, dict):
                    key = str(item.get("capabilityId"))
                    if key.isdecimal() and len(key) < 10:
                        caps[int(key)] = item.get("value")
            found[int(uid)] = Tank(
                int(uid),
                str(dev.get("name") or TITLE),
                flag(dev.get("isAvailable")),
                caps,
            )
    return found


class Client:
    def __init__(self, session: aiohttp.ClientSession, username: str, password: str):
        self._session = session
        self._username = username
        self._password = password
        self._token = ""
        self._expires = self._retry = 0.0
        self._lock = asyncio.Lock()

    async def _call(self, path: str, body: dict | None = None, *, login=False) -> Any:
        if time.monotonic() < self._retry:
            raise Busy
        headers = {"Authorization": f"Bearer {self._token}"}
        params = {}
        if login:
            headers["Authorization"] = f"Basic {COZYTOUCH_CLIENT_ID}"
            params["data"] = {
                "username": "GA-PRIVATEPERSON/" + self._username,
                "password": self._password,
                "grant_type": "password",
                "scope": "openid",
            }
        elif body is not None:
            params["json"] = body
        try:
            async with self._session.request(
                "POST" if params else "GET",
                COZYTOUCH_ATLANTIC_API + path,
                headers=headers,
                allow_redirects=False,
                timeout=aiohttp.ClientTimeout(total=15),
                **params,
            ) as response:
                if response.status == 429:
                    wait = number(response.headers.get("Retry-After")) or 300
                    self._retry = time.monotonic() + max(60, wait)
                    raise Busy
                if response.status == 401:
                    self._expires = 0
                    raise LoginError
                if login and response.status == 400:
                    data = await response.json(content_type=None)
                    if isinstance(data, dict) and data.get("error") == "invalid_grant":
                        raise LoginError
                    raise CloudError
                if response.status != (201 if body is not None else 200):
                    raise CloudError
                data = await response.json(content_type=None)
        except (aiohttp.ClientError, TimeoutError, ValueError) as err:
            raise CloudError from err
        if login and isinstance(data, dict) and data.get("error") == "invalid_grant":
            raise LoginError
        return data

    async def _auth(self):
        if time.monotonic() < self._expires:
            return
        data = await self._call("/users/token", login=True)
        if (
            not isinstance(data, dict)
            or not isinstance(data.get("access_token"), str)
            or not data["access_token"]
        ):
            raise CloudError
        self._token = data["access_token"]
        self._expires = time.monotonic() + max(
            1, (number(data.get("expires_in")) or 3600) - 60
        )

    async def _read(self):
        await self._auth()
        try:
            data = await self._call("/magellan/cozytouch/setupviewv2")
        except LoginError:
            await self._auth()
            data = await self._call("/magellan/cozytouch/setupviewv2")
        return discover(data)

    async def tanks(self) -> dict[int, Tank]:
        async with self._lock:
            return await self._read()

    async def command(self, uid: int, cap: int, value: str) -> None:
        """Recheck model and allowed values before writing. Never replay a POST."""
        async with self._lock:
            tank = (await self._read()).get(uid)
            if not tank or not tank.accepts(cap, value):
                raise CloudError
            await self._execute(uid, cap, value)

    async def write_day(self, uid, day, slots, expected):
        if type(day) is not int or not 1 <= day <= 7:
            raise CloudError
        value = encode_day(slots)
        cap = 244 + day
        async with self._lock:
            tank = (await self._read()).get(uid)
            if not tank or tank.online is not True or not editable(tank.caps):
                raise CloudError
            actual = day_slots(tank.caps.get(cap))
            if actual is None or actual != expected:
                raise CloudError
            if actual != day_slots(value):
                await self._execute(uid, cap, value)

    async def _execute(self, uid, cap, value):
        job = await self._call(
            "/magellan/executions/writecapability",
            {"deviceId": uid, "capabilityId": cap, "value": value},
        )
        if not str(job).isdecimal() or len(str(job)) > 20:
            raise CloudError
        for _ in range(8):
            await asyncio.sleep(1)
            result = await self._call(f"/magellan/executions/{job}")
            state = result.get("state") if isinstance(result, dict) else None
            if state == 3:
                return
            if state not in (1, 2):
                break
        raise CloudError
