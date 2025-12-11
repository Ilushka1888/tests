from playwright.sync_api import Page, expect
from config import Config
import time
import random
import string

class DemoShopPage:
    def __init__(self, page: Page):
        self.page = page

    #Общие тесты
    def open_home(self):
        self.page.goto(Config.DEMO_BASE_URL)

    def open_register_page(self):
        self.open_home()
        self.page.get_by_role("link", name="Register").click()

    def open_login_page(self):
        self.open_home()
        self.page.get_by_role("link", name="Log in").click()

    def open_cart(self):
        self.page.get_by_role("link", name="Shopping cart", exact=True).click()

    @staticmethod
    def generate_unique_email(prefix: str = "autotest") -> str:
        timestamp = int(time.time())
        suffix = "".join(random.choices(string.ascii_lowercase, k=4))
        return f"{prefix}_{timestamp}_{suffix}@example.com"

    #Регистрация
    def register_new_user(self, email: str, password: str):
        """
        TC-REG-001
        """
        self.open_register_page()

        self.page.get_by_label("Male", exact=True).check()

        self.page.get_by_label("First name:").fill("Auto")
        self.page.get_by_label("Last name:").fill("Tester")
        self.page.get_by_label("Email:").fill(email)
        self.page.get_by_label("Password:", exact=True).fill(password)
        self.page.get_by_label("Confirm password:", exact=True).fill(password)

        self.page.get_by_role("button", name="Register").click()

    def assert_registration_success(self):
        success_message = self.page.get_by_text("Your registration completed")
        expect(success_message).to_be_visible()
        expect(self.page.get_by_role("link", name="My account")).to_be_visible()
        expect(self.page.get_by_role("link", name="Log out")).to_be_visible()

    def register_with_existing_email(self, existing_email: str, password: str):
        """
        TC-REG-002
        """
        self.open_register_page()

        self.page.get_by_label("Male", exact=True).check()

        self.page.get_by_label("First name:").fill("Existing")
        self.page.get_by_label("Last name:").fill("User")
        self.page.get_by_label("Email:").fill(existing_email)
        self.page.get_by_label("Password:", exact=True).fill(password)
        self.page.get_by_label("Confirm password:", exact=True).fill(password)

        self.page.get_by_role("button", name="Register").click()

    def assert_existing_email_error(self):
        error = self.page.get_by_text("The specified email already exists")
        expect(error).to_be_visible()

    #Логин
    def login(self, email: str, password: str):
        """
        TC-LOGIN-001
        """
        self.open_login_page()
        self.page.get_by_label("Email:").fill(email)
        self.page.get_by_label("Password:").fill(password)
        self.page.get_by_role("button", name="Log in").click()

    def assert_user_logged_in(self):
        expect(self.page.get_by_role("link", name="My account")).to_be_visible()
        expect(self.page.get_by_role("link", name="Log out")).to_be_visible()

    #Корзина
    def add_first_product_to_cart_from_home(self):
        """
        Добавляем в корзину первый нормальный товар,
        чтобы потом можно было оформить заказ.
        """
        self.open_home()
        self.page.get_by_role("link", name="Books").first.click()
        self.page.get_by_role("button", name="Add to cart").first.click()

    def assert_cart_has_items(self):
        self.open_cart()

        cart_table = self.page.locator("table.cart")
        expect(cart_table).to_be_visible()

        rows = cart_table.get_by_role("row")
        first_product_row = rows.nth(1)

        expect(first_product_row).to_be_visible()

    #Оформление заказа
    def start_checkout_from_cart(self):
        self.open_cart()
        agree_checkbox = self.page.get_by_label("I agree with the terms of service")
        if agree_checkbox.is_visible():
            agree_checkbox.check()
        self.page.get_by_role("button", name="Checkout").click()

    def fill_billing_address_if_needed(self):
        try:
            if self.page.get_by_text("Billing address").is_visible(timeout=3000):
                if self.page.get_by_label("Country:").is_visible():
                    self.page.get_by_label("Country:").select_option("Russia")
                if self.page.get_by_label("City:").is_visible():
                    self.page.get_by_label("City:").fill("Moscow")
                if self.page.get_by_label("Address 1:").is_visible():
                    self.page.get_by_label("Address 1:").fill("Test street 1")
                if self.page.get_by_label("Zip / postal code:").is_visible():
                    self.page.get_by_label("Zip / postal code:").fill("123456")
                if self.page.get_by_label("Phone number:").is_visible():
                    self.page.get_by_label("Phone number:").fill("1234567890")

                self.page.get_by_role("button", name="Continue").click()
        except Exception:
            pass

    def continue_checkout_steps(self):
        """
        По шагам проходим checkout:
        - Shipping address (если есть)
        - Shipping method (выбираем первый вариант)
        - Payment method (выбираем первый вариант)
        - Payment information (просто Continue)
        """

        # === Shipping address (иногда этот шаг появляется) ===
        try:
            if self.page.get_by_text("Shipping address").is_visible(timeout=2000):
                self.page.get_by_role("button", name="Continue").click()
        except Exception:
            # шага может не быть — просто идём дальше
            pass

        # === Shipping method ===
        try:
            if self.page.get_by_text("Shipping method").is_visible(timeout=2000):
                # Выбираем первый доступный способ доставки (radio)
                self.page.get_by_role("radio").first.check()
                self.page.get_by_role("button", name="Continue").click()
        except Exception:
            pass

        # === Payment method ===
        try:
            if self.page.get_by_text("Payment method").is_visible(timeout=2000):
                # Выбираем первый доступный способ оплаты
                self.page.get_by_role("radio").first.check()
                self.page.get_by_role("button", name="Continue").click()
        except Exception:
            pass

        # === Payment information ===
        try:
            if self.page.get_by_text("Payment information").is_visible(timeout=2000):
                self.page.get_by_role("button", name="Continue").click()
        except Exception:
            pass

    def assert_checkout_button_available(self):

        self.open_cart()
        checkout_button = self.page.get_by_role("button", name="Checkout")
        expect(checkout_button).to_be_visible()
        expect(checkout_button).to_be_enabled()

