from data.supabase_client import supabase


def register_user(email, password, full_name):
    response = supabase.auth.sign_up({
        "email": email,
        "password": password,
        "options": {
            "data": {
                "full_name": full_name
            }
        }
    })

    return response

def login_user(email, password):
    response = supabase.auth.sign_in_with_password({
        "email": email,
        "password": password
    })

    return response

def logout_user():
    response = supabase.auth.sign_out()
    return response
