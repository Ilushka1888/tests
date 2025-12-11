import allure
from playwright.sync_api import Page
from demo_shop_page import DemoShopPage
from config import Config


@allure.feature("Регистрация")
@allure.story("TC-REG-001 Успешная регистрация нового пользователя")
def test_tc_reg_001_success_registration(page: Page):
    demo = DemoShopPage(page)
    email = demo.generate_unique_email("reg001")
    password = "P@ssw0rd"

    with allure.step("Регистрируем нового пользователя с уникальным email"):
        demo.register_new_user(email=email, password=password)

    with allure.step("Проверяем успешную регистрацию и авторизацию"):
        demo.assert_registration_success()


@allure.feature("Регистрация")
@allure.story("TC-REG-002 Регистрация с уже существующим email")
def test_tc_reg_002_existing_email(page: Page):
    demo = DemoShopPage(page)
    password = "P@ssw0rd"

    with allure.step("Пробуем зарегистрироваться с уже существующим email"):
        demo.register_with_existing_email(
            existing_email=Config.EXISTING_USER_EMAIL,
            password=password,
        )

    with allure.step("Проверяем сообщение об ошибке, что email уже существует"):
        demo.assert_existing_email_error()


@allure.feature("Авторизация")
@allure.story("TC-LOGIN-001 Успешный вход с корректными данными")
def test_tc_login_001_success_login(page: Page):
    demo = DemoShopPage(page)

    with allure.step("Выполняем вход в систему"):
        demo.login(
            email=Config.LOGIN_USER_EMAIL,
            password=Config.LOGIN_USER_PASSWORD,
        )

    with allure.step("Проверяем, что пользователь авторизован"):
        demo.assert_user_logged_in()


@allure.feature("Корзина")
@allure.story("TC-CART-001 Добавление товара в корзину авторизованным пользователем")
def test_tc_cart_001_add_to_cart(page: Page):
    demo = DemoShopPage(page)

    with allure.step("Логинимся"):
        demo.login(
            email=Config.LOGIN_USER_EMAIL,
            password=Config.LOGIN_USER_PASSWORD,
        )
        demo.assert_user_logged_in()

    with allure.step("Добавляем первый товар с главной страницы в корзину"):
        demo.add_first_product_to_cart_from_home()

    with allure.step("Проверяем, что товар появился в корзине"):
        demo.assert_cart_has_items()


@allure.feature("Оформление заказа")
@allure.story("TC-ORDER-001 Наличие возможности оформить заказ при товаре в корзине")
def test_tc_order_001_checkout(page: Page):
    demo = DemoShopPage(page)

    with allure.step("Логинимся"):
        demo.login(
            email=Config.LOGIN_USER_EMAIL,
            password=Config.LOGIN_USER_PASSWORD,
        )
        demo.assert_user_logged_in()

    with allure.step("Добавляем товар в корзину"):
        demo.add_first_product_to_cart_from_home()

    with allure.step("Проверяем, что в корзине есть товар"):
        demo.assert_cart_has_items()

    with allure.step("Проверяем, что доступна кнопка оформления заказа (Checkout)"):
        demo.assert_checkout_button_available()
