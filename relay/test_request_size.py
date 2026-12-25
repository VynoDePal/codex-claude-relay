import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from aiohttp.test_utils import TestClient, TestServer

from combined_proxy import create_app, max_body_bytes

MB = 1024 * 1024


class RequestSizeTests(unittest.IsolatedAsyncioTestCase):
    async def status_for(self, size):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / 'auth.json').write_text(json.dumps({'tokens': {'access_token': 'test-secret'}}))
            app = create_app(root, 'http://127.0.0.1:9', gpu='', interrupt_watch=False)
            async with TestClient(TestServer(app)) as client:
                body = json.dumps({'model': 'unknown-model', 'input': 'x' * size}).encode()
                response = await client.post('/v1/responses', data=body, headers={
                    'Authorization': 'Bearer test-secret', 'Content-Type': 'application/json'})
                return response.status

    async def test_history_above_64_mb_is_read(self):
        # 400 is the unknown model: the body was accepted and parsed.
        self.assertEqual(await self.status_for(70 * MB), 400)

    async def test_configured_limit_is_enforced(self):
        with patch.dict('os.environ', {'CODEX_RELAY_MAX_BODY_MB': '1'}):
            self.assertEqual(await self.status_for(2 * MB), 413)

    def test_invalid_values_fall_back_and_are_bounded(self):
        for value, expected in (('abc', 256), ('0', 1), ('99999', 1024)):
            with patch.dict('os.environ', {'CODEX_RELAY_MAX_BODY_MB': value}):
                self.assertEqual(max_body_bytes(), expected * MB)


if __name__ == '__main__':
    unittest.main()
