# api-healthcheck-v1

Health check kecil untuk endpoint HTTP: status code, latency, dan (opsional)
satu field JSON dari body. Python 3.9+, stdlib `urllib` saja.

## Pakai

```
python3 main.py https://api.github.com/zen https://example.com
```

Dengan ekspektasi status plus field JSON, dan output JSON untuk monitoring:

```
python3 main.py https://status.example.com/health --expect 200 --json-key status --json
```

Opsi:

- `--timeout` - detik (default 10)
- `--expect` - status HTTP yang dianggap sehat (default 200)
- `--json-key` - ambil field ini dari body JSON
- `--json` - output JSON

Exit code `0` kalau semua sehat, `1` kalau ada yang gagal - aman dipakai di cron
atau pipeline.

## Batasan

Tidak ada retry dan tidak ada concurrency. Sengaja: satu URL satu probe, output
langsung terbaca. Untuk retry, bungkus dengan loop di shell.
