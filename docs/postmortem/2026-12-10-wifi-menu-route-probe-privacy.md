# Privacy gate flagged Wi-Fi route probes

The staged Wi-Fi switch commit stopped at the privacy gate with two
`ip_address` findings. The dry run identified the new helper and its test.
The helper only queried the kernel routing table. The probe and the
simulated response nevertheless contained a public address literal.

The incident lookup found general guidance about safe public metadata and
reviewed content approvals. The scoped repair is to use reserved
documentation addresses for routing lookups and in the test. The repository
scanner and installed hooks stay enabled.

The test for the reserved addresses failed before the repair and passed
afterward. All seven focused tests, Bash syntax, and ShellCheck passed.
