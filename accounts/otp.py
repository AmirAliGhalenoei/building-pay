import random
import string
from django.core.cache import cache



def send_otp(phone, code):
    pass

class OTPService:

    @staticmethod
    def generate_code():
        digits = string.digits
        return "".join(random.choice(digits) for _ in range(6)) 

    def send_otp_for_user(phone):
        code =OTPService.generate_code()
        cache.set(f"user_{phone}", code, timeout=120)
        send_otp(phone, code) 
        return f"Code Send to {phone} | code : {code}"

    def verify_otp(phone, code):
        otp = cache.get(f"user_{phone}")

        if otp and otp == code:
            print("Code Verifyed")
            cache.delete(otp)
            return True
        else:
            print("The code has expired or is incorrect!")
            return False

    def resent_code(phone):
        otp = cache.get(f"user_{phone}")

        if otp:
            cache.delete(otp)
            
        code = OTPService.send_otp_for_user(phone)
        return code
    