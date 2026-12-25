import tomllib
import unittest
from pathlib import Path


class StreamlitNetworkSecurityTests(unittest.TestCase):
    def test_streamlit_server_is_bound_to_localhost(self):
        config_path = Path(__file__).resolve().parents[1] / ".streamlit" / "config.toml"
        self.assertTrue(config_path.is_file(), "Streamlit security configuration is missing")
        with config_path.open("rb") as config_file:
            config = tomllib.load(config_file)
        self.assertEqual(
            config.get("server", {}).get("address"),
            "localhost",
            "The app must not listen on network interfaces",
        )


if __name__ == "__main__":
    unittest.main()
