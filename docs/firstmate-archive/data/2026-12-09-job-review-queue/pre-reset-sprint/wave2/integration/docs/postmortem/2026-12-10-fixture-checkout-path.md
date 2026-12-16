# Fixture checkout import

The first test-discovery invocation raised ModuleNotFoundError for forwarded_review before any case ran. The fixture had selected the firstmate directory as the base for the dated checkout. The actual base is its data directory, verified by resolving ../../../.. from this lane. Correcting that path yielded six expected contract-test failures with the passthrough adapter, followed by a passing suite with the implemented adapter.

The local incident lookup for “ModuleNotFoundError forwarded_review relative checkout path” returned general shared-path findings. Those findings concerned other directories. This was a fixture-local path error. Scope was limited to this lane's initial test discovery. The requested write boundary excludes the external learning registry.
