# Tailscale E2E Mock Testing

## Workflow Usage

From `/home/kevin/linux-config`, start the mock server on localhost port 8787:

```fish
python3 scripts/tailscale_e2e_mock/server.py
```

Confirm Tailscale Serve proxies port 8787 to the tailnet HTTPS URL:

```fish
tailscale serve status
```

On the phone, turn off Wi-Fi, keep mobile data, and connect Tailscale VPN. Open
`https://ubuntu-h7.taila22a4e.ts.net/`, then press `POST mock payload`.

## Smoke Test

Run the mock server contract test:

```fish
python3 -B -m unittest tests.test_tailscale_e2e_mock -v
```

## Expected Output

The test exits 0 with three passing tests:

```text
test_echo_post (tests.test_tailscale_e2e_mock.TailscaleE2EMockTest.test_echo_post) ... ok
test_edge_routes (tests.test_tailscale_e2e_mock.TailscaleE2EMockTest.test_edge_routes) ... ok
test_health_items_profile_and_page (tests.test_tailscale_e2e_mock.TailscaleE2EMockTest.test_health_items_profile_and_page) ... ok

----------------------------------------------------------------------
Ran 3 tests in ...s

OK
```

On the phone page, the badge shows `online` with latency, health returns mock
`ok` checks, the list shows four items, and `POST mock payload` echoes the
request body.

## Open In Viewer

In Neovim: `nvim docs/tailscale-e2e-mock-testing.md`, then press `<F8>` to
toggle the `github-preview.nvim` Chrome preview window. Press `<F9>` to stop
and restart the preview if needed.
