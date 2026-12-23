# ecoMAX860P3-C Test Fixtures

## Overview

`regParams` snapshots from two **ecoMAX860P3-C** pellet boilers (wood pellets, 2 × 70 kW,
cascade with an **ecoMAX 850C** controller), read from the local ecoNET300 API
(`/econet/regParams`). Only `regParams` is included: `sysParams` holds credentials.

## Device

| Field | Boiler 1 | Boiler 2 |
| ----- | -------- | -------- |
| `controllerID` | `ecoMAX860P3-C` | `ecoMAX860P3-C` |
| Module A (`moduleASoftVer`) | `19.33.62.K1` | `19.33.62.K1` |
| Panel (`modulePanelSoftVer`) | `19.20.76` | `19.10.76` |
| ecoNET (`softVer`) | `3.2.3888` | `3.2.3888` |
| `protocolType` | `em` | `em` |
| `routerType` | `mr3020-v3` | `mr3020-v3` |
| `remoteMenu` | `true` | `true` |
| `schemaID` | `25` | `25` |
| Integration | v1.4.1 | v1.4.1 |

## Files

| File | Boiler | `mode` | `statusCO` | Notes |
| ---- | ------ | ------ | ---------- | ----- |
| `regParams_operation.json` (= `regParams.json`) | 2 | `3` (operation) | `0` | 100 % power, feeder and fan running |
| `regParams_paused.json` | 2 | `5` (paused) | `2` | Set temperature reached, waiting |
| `regParams_off.json` | 1 | `0` (off) | `2` | Boiler switched off, cold (~17 °C) |

`statusCO` is **not** a `Mode{}` value: decoded with the mode table it showed **Fire up** for the
switched-off boiler and **Off** while the boiler was burning. See `tests/test_status_co.py`.
