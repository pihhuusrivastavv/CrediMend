from app.core.supabase import supabase


def send_otp(email: str):
    response = supabase.auth.sign_in_with_otp({
        "email": email
    })

    return response


def verify_otp(email: str, token: str):
    response = supabase.auth.verify_otp({
        "email": email,
        "token": token,
        "type": "email"
    })

    return response
