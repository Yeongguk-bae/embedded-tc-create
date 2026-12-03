# Xray 폴더 이름 ↔ AGSRS Feature·Epic 이름 비교

> **2026-11-24 변경 완료**: 아래 2·3·4번 Epic 45개와 대분류 3개(`WebHMI`, `Cloud and Mobile Communication`, `Performance and Stability`)의 폴더 이름을 두 트리 모두 SRS 이름으로 바꿨다.
> - Epic 이름의 `/`는 ` & `로 바꿨다. `/`가 폴더 경로 구분자이기 때문이다. 예: `Force Charge/Discharge` → `Force Charge & Discharge`
> - 4번 추정 5개 중 3개는 폴더 안 TC 제목과 SRS 링크로 대응을 확인했다. `Grid Monitoring`, `Certification for Security`는 빈 폴더였다.
> - 아래 표는 변경 **전** 기록이다. 5·6번(대응 폴더 없음 / Epic 없는 폴더)은 그대로다.

- 조사일: 2026-11-24
- 대상
  - Xray G2T Test Repository의 `/Gen2 - Embedded`, `/Gen2 - Embedded(AI Generated)` (` (AI)` 접미사 제외)
  - AGSRS Feature 14개, Epic 94개
- 두 트리의 구조는 같다. 차이는 AI 트리에만 있는 `Performance And Stability (AI)/Storage Device Reliability (AI)` 하나다 (G2T-2858 업로드 때 생성).
- 비교 기준: SRS 제목에서 `[SIDxxxx]`, `[SysRS][SIDxxxx]` 태그를 뺀 이름 vs 폴더 이름. **대소문자도 구분한다.**

| 구분 | Feature | Epic |
|---|---|---|
| 일치 | 8 | 30 |
| 대소문자만 다름 | 1 | 24 |
| 표기 다름 (띄어쓰기·기호·단어) | 2 | 16 |
| 대응 폴더 추정 (이름이 많이 다름) | – | 5 |
| 대응 폴더 없음 | 3 | 19 |

## 1. Feature (대분류 폴더)

| SRS | Feature 이름 | 폴더 이름 | 차이 |
|---|---|---|---|
| AGSRS-17 | `WebHMI` | `Web HMI` | 띄어쓰기 |
| AGSRS-67 | `Cloud and Mobile Communication` | `Cloud-Mobile Communication` | 표기 (제목은 축약어 `CMC`) |
| AGSRS-200 | `Performance and Stability` | `Performance And Stability` | 대소문자 (`and`) |
| AGSRS-482 | `Real-time monitor` | 없음 → 2026-12-03 main에 `Real-time monitor` 생성 | |
| AGSRS-502 | `Simulator` | 없음 | |
| AGSRS-582 | `Diagnosis` | 없음 | |

폴더만 있고 Feature가 없는 대분류: `ESS-T Load Control`, `Intergration Test`

## 2. Epic (중분류 폴더) – 대소문자만 다름

| SRS | 대분류 | Epic 이름 | 폴더 이름 |
|---|---|---|---|
| AGSRS-15 | Interface | `OCPP support` | `OCPP Support` |
| AGSRS-16 | Interface | `Matter support` | `Matter Support` |
| AGSRS-18 | WebHMI | `Real-time device monitoring` | `Real-time Device Monitoring` |
| AGSRS-19 | WebHMI | `Error display` | `Error Display` |
| AGSRS-21 | WebHMI | `Configuration-Basic power control` | `Configuration-Basic Power Control` |
| AGSRS-23 | WebHMI | `Grid profile management` | `Grid Profile Management` |
| AGSRS-484 | WebHMI | `Advanced monitoring & dashboard` | `Advanced Monitoring & Dashboard` |
| AGSRS-489 | WebHMI | `System management` | `System Management` |
| AGSRS-26 | Log | `External device log data collection` | `External Device Log Data Collection` |
| AGSRS-28 | Log | `Automatic file deletion` | `Automatic File Deletion` |
| AGSRS-29 | Log | `Cloud upload and deletion` | `Cloud Upload and Deletion` |
| AGSRS-31 | Log | `Handling network disruption` | `Handling Network Disruption` |
| AGSRS-32 | Log | `System monitoring & reporting` | `System Monitoring & Reporting` |
| AGSRS-498 | Log | `Upload with data traffic calculation` | `Upload With Data Traffic Calculation` |
| AGSRS-71 | CMC | `Site Control From Cloud` | `Site Control from Cloud` |
| AGSRS-82 | CMC | `Update the data from Cloud` | `Update The Data from Cloud` |
| AGSRS-551 | CMC | `Setting from Cloud` | `Setting From Cloud` |
| AGSRS-552 | CMC | `Periodic telemetry data upload to server` | `Periodic Telemetry Data Upload to Server` |
| AGSRS-553 | CMC | `Device information synchronization with server` | `Device Information Synchronization With Server` |
| AGSRS-109 | External Interface | `Modbus configuration for SunSpec` | `Modbus Configuration for Sunspec` |
| AGSRS-215 | Unified Edge Platform | `Azure communication` | `Azure Communication` |
| AGSRS-218 | Unified Edge Platform | `Flexible connectivity` | `Flexible Connectivity` |
| AGSRS-219 | Unified Edge Platform | `Telemetry foundation` | `Telemetry Foundation` |
| AGSRS-331 | Unified Edge Platform | `Local communication` | `Local Communication` |

## 3. Epic – 표기 다름

| SRS | 대분류 | Epic 이름 | 폴더 이름 | 차이 |
|---|---|---|---|---|
| AGSRS-348 | External Interface | `MCU configuration/control/monitoring` | `MCU Configuration & Control` | `/`→`&`, monitoring 빠짐 |
| AGSRS-103 | External Interface | `PCS configuration/control/monitoring` | `PCS Configuration & Control` | `/`→`&`, monitoring 빠짐 |
| AGSRS-104 | External Interface | `BMS configuration/monitoring` | `BMS Configuration & Control` | monitoring → Control |
| AGSRS-105 | External Interface | `Microinverter configuration/control/Monitoring` | `MicroInverter Configuration & Control` | `MicroInverter`, monitoring 빠짐 |
| AGSRS-106 | External Interface | `SmartCB configuration/control/monitoring` | `Smart CB Configuration & Control & Monitoring` | `Smart CB`, `/`→`&` |
| AGSRS-107 | External Interface | `Update the monitoring data for SunSpec` | `Update the Data for Sunspec` | monitoring 빠짐, `Sunspec` |
| AGSRS-108 | External Interface | `Configuration/control for SunSpec` | `Configuration & Control for Sunspec` | `/`→`&`, `Sunspec` |
| AGSRS-118 | External Interface | `3rd-party DER configuration` | `3rd Party DER Configuration` | `-` 없음, 대소문자 |
| AGSRS-119 | External Interface | `IEEE 2030.5 support` | `IEEE2030.5 Support` | 띄어쓰기, 대소문자 |
| AGSRS-677 | Energy Control | `Force Charge/Discharge` | `Force Charge , Discharge` | `/`→` , ` |
| AGSRS-151 | SW Update Lifecycle | `Site Update Orchestration, State & Recovery Process` | `Site Update Orchestration, State & Recovery` | Process 빠짐 |
| AGSRS-152 | SW Update Lifecycle | `MCU, MI & CBOX Firmware Update` | `MCU,MI,CBOX Firmware Update` | 띄어쓰기, `&`→`,` |
| AGSRS-160 | SW Update Lifecycle | `PCS/BMS/BPU/CBOX Update, Backup & Recovery` | `PCS, BMS, BPU, CBOX Update, Backup & Recovery` | `/`→`, ` |
| AGSRS-162 | SW Update Lifecycle | `USB, Offline & Secure Rescue Update` | `USB Offline, Secure Rescue Update` | 기호 위치 |
| AGSRS-359 | SW Update Lifecycle | `Common Update Logging, Result, History & Diagnostics Sink` | `Common Update Logging, Result, History` | `& Diagnostics Sink` 빠짐 |
| AGSRS-400 | SW Update Lifecycle | `EMS/MPU Software, Container & Boot Update` | `EMS,MPU Software, Container,Boot Update` | `/`→`,`, `&`→`,` |

## 4. Epic – 대응 폴더 추정 (확인 필요)

| SRS | 대분류 | Epic 이름 | 추정 폴더 |
|---|---|---|---|
| AGSRS-20 | WebHMI | `Login` | `Web HMI Login` |
| AGSRS-120 | External Interface | `External meter monitoring` | `Grid Monitoring` |
| AGSRS-191 | Security | `UL2941 Certification Ready` | `Certification for Security` |
| AGSRS-205 | Performance and Stability | `Software Update Performance & Time Budget` | `Software Update Speed` |
| AGSRS-217 | Unified Edge Platform | `UniEP Update Adapter & Installed-Criteria Handling` | `Remote Update` |

## 5. Epic – 대응 폴더 없음

| SRS | 대분류 | Epic 이름 |
|---|---|---|
| AGSRS-1 | Interface | `Communication Interface` |
| AGSRS-486 | WebHMI | `Test/simulation functions` |
| AGSRS-487 | WebHMI | `Error code list` |
| AGSRS-179 | SW Update Lifecycle | `Update Client Interface & Event Mapping` |
| AGSRS-185 | SW Update Lifecycle | `Software Update Certification & Audit Evidence` |
| AGSRS-506 | Security | `SBOM Management (CVE, CWE, EMBA)` |
| AGSRS-202 | Performance and Stability | `Control Response Time` |
| AGSRS-203 | Performance and Stability | `Data Processing Performance` |
| AGSRS-206 | Performance and Stability | `Communication Protocol Performance` |
| AGSRS-207 | Performance and Stability | `IPC Performance` |
| AGSRS-208 | Performance and Stability | `System Resource Performance` |
| AGSRS-209 | Performance and Stability | `System Stability` |
| AGSRS-210 | Performance and Stability | `Storage Device Reliability` (AI 트리에만 생성됨) |
| AGSRS-211 | Performance and Stability | `Filesystem Integrity` |
| AGSRS-483, 493 | Real-time monitor | `Real-time Monitoring Data Query`, `Periodic Real-time Monitoring Report to Cloud` (2026-12-03 main에 생성) |
| AGSRS-503, 505 | Simulator | `Commissioning Simulation`, `Energy Control Simulation` |
| AGSRS-392 | Diagnosis | `Diagnostic Monitor` |

## 6. Epic이 없는 폴더 (위 4번 추정 제외)

| 대분류 폴더 | 중분류 폴더 |
|---|---|
| Interface | CAN Interface, Ethernet Interface, Ethernet Config & Monitoring, Rest API Support, Modbus Interface, Cloud Communication Protocol, Internal IPC Protocol |
| Web HMI | Web HMI Update, Sanity Check, Web HMI Support, Reusable Web HMI Architecture, Zero-touch Device Provisioning |
| Log | EMS System Log Support, Log Policy, Generate The Error Code, Supported Log Types, Storage for Each Log Type, Storage Capacity & Criteria, Log Compression, Upload Directory, Upload Policy, Upload Request, Log Level Configuration |
| System | LTE Support, Hardware Resource, WiFi Communication, Bluetooth Communication, Peripheral Control, System Features, Button Support, Internal LED Support, System Architecture |
| Cloud-Mobile Communication | Upload the Monitoring Data to Cloud, Mobile Communication Management, Upload the Config Data to Cloud, Connection to Cloud, Messaging Management, Storage Management, Mobile Device Management |
| External Interface | Common Device Management, Common Monitoring & Control |
| Energy Control | Basic Energy Policy Operation, Integration Of Energy Schedule in DB, Power Control |
| Security | User Authentication & Access Control, Encryption, Network Security, Security Activity Logging |
| Performance And Stability | Long Term |

## 업로드 영향 (변경 전)
- `upload.py`는 `<대분류> (AI)/<중분류> (AI)` 폴더를 이름 그대로 찾는다. 이름이 다르면 같은 Epic 폴더가 하나 더 생긴다.
- 대분류는 `config.json`의 `folder_alias`로 맞춘다. 중분류(2·3·4번)는 아직 대응하지 않는다.
