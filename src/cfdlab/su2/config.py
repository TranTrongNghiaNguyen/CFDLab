"""
SU2 configuration file.
"""

from pathlib import Path


class SU2Config:
    """
    Representation of an SU2 configuration file.
    """

    def __init__(self, filename: str | Path):

        self.filename = Path(filename)

        self.parameters: dict[str, object] = {}

    def __repr__(self):

        return f"SU2Config('{self.filename}')"

    def __getitem__(self, key: str):

        return self.parameters[key]

    def __setitem__(self, key: str, value):

        self.parameters[key] = value

    def __contains__(self, key: str):

        return key in self.parameters

    def keys(self):

        return self.parameters.keys()

    def items(self):

        return self.parameters.items()

    def _parse_value(self, value: str):
        """
        Convert SU2 values into Python objects.
        """

        value = value.strip()

        if value.upper() == "YES":
            return True

        if value.upper() == "NO":
            return False

        try:
            return int(value)
        except ValueError:
            pass

        try:
            return float(value)
        except ValueError:
            pass

        return value

    def read(self):
        """
        Read an SU2 configuration file.
        """

        self.parameters.clear()

        if not self.filename.exists():
            raise FileNotFoundError(self.filename)

        with open(self.filename, "r") as f:

            for line in f:

                line = line.strip()

                if not line:
                    continue

                if line.startswith("%"):
                    continue

                if "=" not in line:
                    continue

                key, value = line.split("=", 1)

                self.parameters[key.strip()] = self._parse_value(value)

    def write(self):
        """
        Write the configuration back to disk.
        """

        with open(self.filename, "w") as f:

            for key, value in self.parameters.items():

                if isinstance(value, bool):
                    value = "YES" if value else "NO"

                f.write(f"{key} = {value}\n")
