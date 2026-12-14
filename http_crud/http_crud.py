# ---------- Импортируем модули ----------
import argparse
import requests
import logging
import sys
from exceptions import CLIError, APIError

# ---------- Настраиваем логгер ---------
def setup_logging(verbose: bool = False) -> None:
    """Настраивает логирование."""

    # Если будет передан флаг -v тогда уровень DEBUG
    level = logging.DEBUG if verbose else logging.INFO

    # Настройка логгирования
    logging.basicConfig(
        format="%(asctime)s [%(levelname)s] %(message)s",
        level=level,
        encoding="utf-8",
    )

# Создаем логгер
logger = logging.getLogger(__name__)

# ---------- Прописываем функции CRUD ----------

# Пишем функцию отображения списка пользователей
def list_users(session: requests.Session, base_url:str, page: int = 1, 
               timeout: float = 5.0) -> dict:
    """
    Функция отображает всех пользователей в виде словаря
    """

    # Адрес
    url = f"{base_url.rstrip('/')}/users"

    # Параметры запроса
    params = {"page": page}

    try:
        logger.info("Выполняем GET-запрос...")
        r = session.get(
            url=url, 
            params=params, timeout=timeout
            )
        r.raise_for_status()
        logger.info("Запрос успешно выполнен")
        return r.json()

    except requests.RequestException as e:
        raise APIError(
            f"Ошибка при получении списка пользователей: {e}"
        ) from e

# Пишем функцию создания пользователя на сервере
def create_user(session: requests.Session, base_url:str, name: str, job: str, 
                timeout: float = 5.0) -> dict:
    """
    Функция которая создает на сервере пользователя,
    при успехе возвращает словарь
    """

    # Адрес
    url = f"{base_url.rstrip('/')}/users"

    # Создаем список который передаем на сервер
    data = {"name": name, "job": job}

    # Выполняем POST-запрос
    try:
        logger.info("Выполняем POST-запрос...")
        r = session.post(url=url, json=data, timeout=timeout)
        r.raise_for_status()
        logger.info("Запрос успешно выполнен")
        return r.json()

    # Обрабатываем ошибку
    except requests.RequestException as e:
        raise APIError(
            f"Ошибка при создании нового пользователя: {e}"
        ) from e

# Пишем функцию чтения пользователя на сервере
def get_user(session: requests.Session, base_url:str, user_id: int | str, 
             timeout: float = 5.0) -> dict:
    """
    Функция обращается к серверу и возвращает
    пользователя с переданным id,
    при успехе возвращает словарь
    """

    # Адрес
    url = f"{base_url.rstrip('/')}/users/{user_id}"

    # Выполняем GET-запрос
    try:
        logger.info("Выполняем GET-запрос...")
        r = session.get(url=url, timeout=timeout)
        r.raise_for_status()
        logger.info("Запрос успешно выполнен")
        return r.json()

    # Обрабатываем ошибку
    except requests.RequestException as e:
        raise APIError(
            f"Ошибка при получении данных пользователя: {e}"
        ) from e

# Пишем функцию обновления пользователя на сервере
def update_user(session: requests.Session, base_url:str, user_id: int | str, 
                timeout: float = 5.0, **fields) -> dict:
    """
    Функция обновляет данные пользователя,
    при успехе возвращает словарь
    """

    # Адрес
    url = f"{base_url.rstrip('/')}/users/{user_id}"

    # Выполняем запрос
    try:
        logger.info("Выполняем PATCH-запрос...")
        r = session.patch(url=url, json=fields, timeout=timeout)
        r.raise_for_status()
        logger.info("Запрос успешно выполнен")
        return r.json()

    # Обрабатываем ошибку
    except requests.RequestException as e:
        raise APIError(
            f"Ошибка при обновлении пользователя: {e}"
        ) from e

# Пишем функцию удаления пользователя на сервере
def delete_user(session: requests.Session, base_url:str, user_id: int | str, 
                timeout: float = 5.0) -> None:
    """
    Удаляет пользователя через DELETE, логгирует успех/ошибку.
    """
    # константы
    url = f"{base_url.rstrip('/')}/users/{user_id}"

    try:
        logger.info("Выполняется DELETE-запрос")
        r = session.delete(url=url, timeout=timeout)
        r.raise_for_status()
        logger.info("Пользователь успешно удалён")

    except requests.RequestException as e:
        raise APIError(
            f"Ошибка при удалении пользователя: {e}"
        ) from e

# ---------- Функция обязательных аргументов пользователя ----------

def user_args(p, required=True):
    p.add_argument("--name", required=required, help="Имя Пользователя")

    p.add_argument("--job", required=required, help="Должность пользователя")

# ---------- Настройки самого парсера ----------

# Создаем главный (Корневой) парсер софта
parser = argparse.ArgumentParser(description="CRUD CLI")
parser.add_argument(
    "--base-url",
    default="https://reqres.in/api",
    help="Базовый URL API",
)
parser.add_argument(
    "--timeout",
    type=float,
    default=5.0,
    help="Таймаут запросов в секундах",
)
parser.add_argument(
    "-v", "--verbose",
    action="store_true",
    help="Включить DEBUG-логирование",
)

# Первый уровень: субпарсеры
resource_parsers = parser.add_subparsers(dest="resource", required=True)

# Субпарсер users
users_parser = resource_parsers.add_parser("users")

# Второй уровень: команды субпарсера users
users_commands = users_parser.add_subparsers(dest="action", required=True)

# ---------- Создаем действия к субпарсеру users ----------

list_parser = users_commands.add_parser("list", help="Список пользователей")
list_parser.add_argument(
    "--page",
    type=int,
    default=1,
    help="Номер страницы",
)

get_parser = users_commands.add_parser(
    "get", 
    help="Получить пользователя по id"
)
get_parser.add_argument("id", help="ID пользователя")   

create_parser = users_commands.add_parser(
    "create", 
    help="Создать пользователя"
)
user_args(create_parser, required=True)

update_parser = users_commands.add_parser(
    "update", 
    help="Обновить пользователя"
)
update_parser.add_argument("id", type=int, help="ID пользователя")
user_args(update_parser, required=False)

delete_parser = users_commands.add_parser(
    "delete", 
    help="Удалить пользователя"
)
delete_parser.add_argument("id", type=int, help="ID пользователя")

# ---------- Прописываем логику выполнения подкоманд ----------
def main() -> None:
    """Управляет выполнением программы."""

    args = parser.parse_args()
    setup_logging(args.verbose)

    try:
        # Создаём HTTP-сессию
        with requests.Session() as session:

            if args.resource == "users":

                # Получение списка пользователей
                if args.action == "list":
                    result = list_users(
                        session=session,
                        base_url=args.base_url,
                        page=args.page,
                        timeout=args.timeout,
                    )
                    print(result)

                # Получение пользователя по ID
                elif args.action == "get":
                    result = get_user(
                        session=session,
                        base_url=args.base_url,
                        user_id=args.id,
                        timeout=args.timeout,
                    )
                    print(result)

                # Создание пользователя
                elif args.action == "create":
                    result = create_user(
                        session=session,
                        base_url=args.base_url,
                        name=args.name,
                        job=args.job,
                        timeout=args.timeout,
                    )
                    print(result)

                # Обновление пользователя
                elif args.action == "update":

                    fields = {
                        key: value
                        for key, value in {
                            "name": args.name,
                            "job": args.job,
                        }.items()
                        if value is not None
                    }

                    if not fields:
                        raise CLIError(
                            "Нужно указать хотя бы --name или --job"
                        )

                    result = update_user(
                        session=session,
                        base_url=args.base_url,
                        user_id=args.id,
                        timeout=args.timeout,
                        **fields,
                    )
                    print(result)

                # Удаление пользователя
                elif args.action == "delete":
                    delete_user(
                        session=session,
                        base_url=args.base_url,
                        user_id=args.id,
                        timeout=args.timeout,
                    )
                    print(f"Пользователь {args.id} удалён")

    # Обработка ошибок API
    except APIError as e:
        logger.error("%s", e)
        sys.exit(1)

    # Обработка остальных ошибок CLI
    except CLIError as e:
        logger.error("%s", e)
        sys.exit(1)

if __name__ == "__main__":
    main()