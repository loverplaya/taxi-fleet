"""Роли пользователей и допустимые статусы объектов"""

# Роли
ROLE_DRIVER = "Таксист"
ROLE_DISPATCHER = "Диспетчер"
ROLE_ADMIN = "Администратор"
ROLES = (ROLE_DRIVER, ROLE_DISPATCHER, ROLE_ADMIN)

# Статусы водителя
DRIVER_FREE = "Свободен"
DRIVER_BUSY = "На заказе"
DRIVER_STATUSES = (DRIVER_FREE, DRIVER_BUSY)

# Статусы автомобиля
CAR_ON_LINE = "На линии"
CAR_IN_REPAIR = "В ремонте"
CAR_WRITTEN_OFF = "Списан"
CAR_STATUSES = (CAR_ON_LINE, CAR_IN_REPAIR, CAR_WRITTEN_OFF)

# Статусы заказа
ORDER_ACCEPTED = "Принят"
ORDER_DONE = "Завершен"
ORDER_CANCELED = "Отменен"
ORDER_STATUSES = (ORDER_ACCEPTED, ORDER_DONE, ORDER_CANCELED)
