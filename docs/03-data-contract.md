# Контракты данных и словарь признаков

## Основные сущности
| Таблица | Ключ | Поля (сокращённо) |
|---|---|---|
| `applications` | application_id | client_pseudo_id, created_at, channel, region, status |
| `profiles` | application_id | age, sex, bmi, icd10[], goals[], budget_rub, duration_days, pregnant |
| `bookings` | booking_id | application_id, program_id, arrival_date, price_rub, prepayment_share |
| `stays` | booking_id | arrival_date, departure_date, outcome (completed/cancelled/no_show) |
| `programs` | program_id | title, price_rub, duration_days, goals[], icd10_indications[], procedures[], intensity |
| `events` | event_id | type, ts, application_id, payload (показы/клики/обратная связь) |

## Словарь признаков (`FEATURESET_VERSION = fs-2026.11`)
| Признак | Тип | Описание |
|---|---|---|
| age | float | возраст, лет |
| age_bucket_code | float | child / 18-35 / 36-55 / 56+ |
| sex_male | float | 1 — мужской пол |
| bmi / bmi_missing | float | ИМТ и флаг отсутствия |
| icd10_count | float | число кодов диагноза |
| pregnant | float | признак беременности |
| budget_per_day | float | бюджет / длительность |
| duration_days | float | желаемая длительность |
| lead_time_days | float | дни до заезда |
| prepayment_share | float | доля предоплаты 0..1 |
| prior_no_shows | float | число прошлых срывов |
| season_code | float | winter/spring/summer/autumn |
| channel_code | float | web/phone/aggregator/bot |
| goal_* | float | one-hot целей (5 шт.) |

## Запрещённые (leakage) поля
`stay_completed`, `payment_status`, `cancel_date`, `no_show`, `refund_amount` — контроль
`kurort_ai.ingest.validate.assert_no_leakage`.

## Инварианты
1. Все даты — UTC + локальная дата заезда отдельно.
2. `profile.icd10` — коды формата `^[A-Z][0-9]{2}(\.[0-9]{1,2})?$`.
3. Ответ сервиса всегда содержит `model_version`, `featureset_version`, `request_id`.
4. Версия featureset несовместима → fail-fast, а не «тихая» деградация.
