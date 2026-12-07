-- Схема базы данных(PostgreSQL, UTF-8).

CREATE TABLE IF NOT EXISTS tariffs (
    id           INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name         TEXT           NOT NULL,
    base_rate    NUMERIC(10, 2) NOT NULL,
    price_per_km NUMERIC(10, 2) NOT NULL,
    CONSTRAINT tariffs_name_unique UNIQUE (name),
    CONSTRAINT tariffs_base_rate_check CHECK (base_rate >= 0),
    CONSTRAINT tariffs_price_per_km_check CHECK (price_per_km >= 0)
);

CREATE TABLE IF NOT EXISTS drivers (
    id             INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    full_name      TEXT NOT NULL,
    phone          TEXT NOT NULL,
    license_number TEXT NOT NULL,
    status         TEXT NOT NULL DEFAULT 'Свободен',
    CONSTRAINT drivers_license_unique UNIQUE (license_number),
    CONSTRAINT drivers_status_check CHECK (status IN ('Свободен', 'На заказе'))
);

CREATE TABLE IF NOT EXISTS cars (
    id           INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    brand_model  TEXT    NOT NULL,
    plate_number TEXT    NOT NULL,
    tariff_id    INTEGER NOT NULL REFERENCES tariffs (id),
    status       TEXT    NOT NULL DEFAULT 'На линии',
    CONSTRAINT cars_plate_unique UNIQUE (plate_number),
    CONSTRAINT cars_status_check CHECK (status IN ('На линии', 'В ремонте', 'Списан'))
);

CREATE TABLE IF NOT EXISTS orders (
    id             INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    created_at     TIMESTAMP      NOT NULL DEFAULT CURRENT_TIMESTAMP,
    pickup_address TEXT           NOT NULL,
    dest_address   TEXT           NOT NULL,
    tariff_id      INTEGER        NOT NULL REFERENCES tariffs (id),
    distance_km    NUMERIC(6, 1)  NOT NULL,
    cost           NUMERIC(10, 2) NOT NULL,
    driver_id      INTEGER        NOT NULL REFERENCES drivers (id) ON DELETE RESTRICT,
    status         TEXT           NOT NULL DEFAULT 'Принят',
    closed_at      TIMESTAMP,
    CONSTRAINT orders_distance_check CHECK (distance_km > 0),
    CONSTRAINT orders_cost_check CHECK (cost >= 0),
    CONSTRAINT orders_status_check CHECK (status IN ('Принят', 'Завершен', 'Отменен'))
);

CREATE INDEX IF NOT EXISTS orders_created_at_idx ON orders (created_at);
CREATE INDEX IF NOT EXISTS orders_closed_at_idx ON orders (closed_at);

-- У одного водителя не может быть двух активных заказов одновременно.
CREATE UNIQUE INDEX IF NOT EXISTS orders_one_active_per_driver
    ON orders (driver_id) WHERE status = 'Принят';

INSERT INTO tariffs (name, base_rate, price_per_km) VALUES
    ('Эконом', 50.00, 25.00),
    ('Комфорт', 80.00, 30.00),
    ('Бизнес', 150.00, 45.00)
ON CONFLICT (name) DO NOTHING;
