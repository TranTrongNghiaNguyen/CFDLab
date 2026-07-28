class GeometryCache:
    """Generic cache for geometry-related computed data."""

    def __init__(self):
        self._cache = {}

    def set(self, name, key, value):
        self._cache.setdefault(name, {})[key] = value

    def get(self, name, key):
        return self._cache.get(name, {}).get(key)

    def exists(self, name, key):
        return key in self._cache.get(name, {})

    def remove(self, name, key):
        if name in self._cache:
            self._cache[name].pop(key, None)

            if not self._cache[name]:
                del self._cache[name]

    def clear(self):
        self._cache.clear()

    def clear_model(self, name):
        self._cache.pop(name, None)