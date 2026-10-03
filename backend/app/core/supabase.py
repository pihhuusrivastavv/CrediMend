import os
import httpx

from dotenv import load_dotenv
from supabase import Client, create_client
from supabase.lib.client_options import SyncClientOptions

load_dotenv()

supabase_url = os.getenv("SUPABASE_URL")
supabase_key = os.getenv("SUPABASE_KEY")

if not supabase_url or not supabase_key:
    raise ValueError("SUPABASE_URL or SUPABASE_KEY is missing")

http_client = httpx.Client(timeout=20.0)

options = SyncClientOptions(
    httpx_client=http_client
)

supabase: Client = create_client(
    supabase_url,
    supabase_key,
    options=options
)