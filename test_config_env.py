import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from config import Config, load_local_env

BASE = {"BYBIT_API_KEY":"fake-key","BYBIT_API_SECRET":"fake-secret","TELEGRAM_BOT_TOKEN":"fake-token","TELEGRAM_ADMIN_ID":"123"}

class ConfigEnvTest(unittest.TestCase):
    def test_railway(self):
        with patch.dict(os.environ, {**BASE, "TELEGRAM_CHAT_ID":"456", "TRADING_ENABLED":"true", "MAX_SAME_SIDE":"2"}, clear=True):
            c=Config.from_env()
            self.assertEqual((c.tg_admin_id,c.tg_chat_id,c.max_same_side,c.mode,c.autostart),(123,456,2,"DEMO",True))
            self.assertNotIn("fake-secret",repr(c))
    def test_hard_cap_two_in_all_modes(self):
        for mode in ("DEMO", "MAINNET"):
            with patch.dict(os.environ,{**BASE,"BYBIT_MODE":mode,"MAX_OPEN_POSITIONS":"5","MAX_SAME_SIDE":"5"},clear=True):
                c=Config.from_env()
                self.assertEqual((c.max_open_positions,c.max_same_side),(2,2))
    def test_disable(self):
        with patch.dict(os.environ,{**BASE,"TRADING_ENABLED":"false"},clear=True):
            c=Config.from_env()
            self.assertFalse(c.autostart)
            self.assertEqual(c.tg_chat_id,123)
    def test_explicit_autostart(self):
        with patch.dict(os.environ,{**BASE,"TRADING_ENABLED":"true","AUTOSTART":"false"},clear=True):
            self.assertFalse(Config.from_env().autostart)
    def test_mainnet_not_started_by_legacy_flag(self):
        with patch.dict(os.environ,{**BASE,"BYBIT_MODE":"MAINNET","TRADING_ENABLED":"true"},clear=True):
            self.assertFalse(Config.from_env().autostart)
    def test_local_dotenv_env_precedence(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/".env"
            path.write_text("\n".join(f"{k}={v}" for k,v in BASE.items())+"\nBYBIT_MODE=DEMO\nMAX_SAME_SIDE=2\n",encoding="utf-8")
            with patch.dict(os.environ,{"BYBIT_API_KEY":"railway-key"},clear=True):
                load_local_env(path)
                c=Config.from_env()
                self.assertEqual(c.api_key,"railway-key")
                self.assertEqual(c.mode,"DEMO")
if __name__=="__main__":
    unittest.main()
