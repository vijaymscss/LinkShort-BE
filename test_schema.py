from schemas.url_schema import URLCreateRequest

# Valid URL
data = URLCreateRequest(
    original_url="https://www.google.com"
)

print("Valid URL:", data.original_url)

# Invalid URL
try:
    URLCreateRequest(
        original_url="ftp://example.com"
    )
except Exception as error:
    print("Validation error:", error)