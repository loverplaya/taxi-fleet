-- Демонстрационные данные (загружаются только в пустую таблицу водителей).

INSERT INTO drivers (full_name, phone, license_number, status) VALUES
    ('Иванов Иван Иванович',       '+79121112421', '9900 123456', 'Свободен'),
    ('Петров Пётр Петрович',       '+79123334455', '9901 654321', 'Свободен'),
    ('Сидоров Алексей Николаевич', '+79125556677', '9902 111222', 'Свободен'),
    ('Кузнецова Мария Сергеевна',  '+79127778899', '9903 333444', 'Свободен');

INSERT INTO cars (brand_model, plate_number, tariff_id, status) VALUES
    ('Hyundai Solaris',  'А123АА777', (SELECT id FROM tariffs WHERE name = 'Эконом'),  'На линии'),
    ('Kia Rio',          'В456ВВ43',  (SELECT id FROM tariffs WHERE name = 'Эконом'),  'На линии'),
    ('Toyota Camry',     'Е789КХ43',  (SELECT id FROM tariffs WHERE name = 'Комфорт'), 'В ремонте'),
    ('Mercedes E-Class', 'К321МН116', (SELECT id FROM tariffs WHERE name = 'Бизнес'),  'На линии');

INSERT INTO orders
    (created_at, pickup_address, dest_address, tariff_id, distance_km, cost, driver_id, status, closed_at)
VALUES
    ('2026-11-20 09:15', 'ул. Ленина, 10', 'ул. Ленина, 11',
        (SELECT id FROM tariffs WHERE name = 'Эконом'), 5.0, 175.00,
        (SELECT id FROM drivers WHERE license_number = '9900 123456'), 'Завершен', '2026-11-20 09:40'),
    ('2026-11-21 18:30', 'пр-т Октябрьский, 45', 'ул. Московская, 7',
        (SELECT id FROM tariffs WHERE name = 'Эконом'), 12.4, 360.00,
        (SELECT id FROM drivers WHERE license_number = '9901 654321'), 'Завершен', '2026-11-21 19:05'),
    ('2026-11-24 07:50', 'ул. Воровского, 3', 'Железнодорожный вокзал',
        (SELECT id FROM tariffs WHERE name = 'Комфорт'), 8.0, 320.00,
        (SELECT id FROM drivers WHERE license_number = '9902 111222'), 'Завершен', '2026-11-24 08:20'),
    ('2026-11-26 21:10', 'ул. Профсоюзная, 12', 'Аэропорт Победилово',
        (SELECT id FROM tariffs WHERE name = 'Бизнес'), 10.0, 600.00,
        (SELECT id FROM drivers WHERE license_number = '9903 333444'), 'Завершен', '2026-11-26 21:55'),
    ('2026-11-27 12:00', 'ул. Карла Маркса, 25', 'ул. Щорса, 2',
        (SELECT id FROM tariffs WHERE name = 'Эконом'), 3.5, 137.50,
        (SELECT id FROM drivers WHERE license_number = '9900 123456'), 'Отменен', '2026-11-27 12:03');
