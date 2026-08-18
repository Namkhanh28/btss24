import json
import time
import uuid

from starlette.types import ASGIApp, Receive, Scope, Send

ROLE_PERMISSIONS = {
    ("GET", "/api/v1/salary/modify"): {"ADMIN", "HR"},
    ("GET", "/api/v1/system/settings"): {"ADMIN"},
    ("GET", "/api/v1/profile"): {"ADMIN", "HR", "STAFF"},
}


class RBACMiddleware:
    """
    Custom Middleware phân quyền tập trung.

    Quy trình:
    1. Lấy X-User-Role.
    2. Xác định endpoint cần role nào.
    3. So sánh role.
    4. Sai quyền -> 403.
    5. Đúng quyền -> request đi tiếp.

    Middleware không xử lý Authentication thực sự.
    Trong bài này role được giả lập bằng header X-User-Role.
    """

    def __init__(self, app: ASGIApp):
        self.app = app

    async def __call__(
        self,
        scope: Scope,
        receive: Receive,
        send: Send,
    ):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        method = scope.get("method", "").upper()
        path = scope.get("path", "")

        if method == "OPTIONS":
            await self.app(scope, receive, send)
            return

        if path in {"/health", "/docs", "/openapi.json", "/redoc"}:
            await self.app(scope, receive, send)
            return

        required_roles = ROLE_PERMISSIONS.get((method, path))

        if required_roles is None:
            await self.app(scope, receive, send)
            return

        headers = dict(scope.get("headers", []))
        raw_role = headers.get(b"x-user-role")

        if raw_role is None:
            await self._permission_denied(send)
            return

        try:
            role = raw_role.decode("utf-8").strip().upper()
        except UnicodeDecodeError:
            await self._permission_denied(send)
            return

        if role not in required_roles:
            await self._permission_denied(send)
            return

        await self.app(scope, receive, send)

    async def _permission_denied(self, send: Send):
        body = json.dumps(
            {"error": "Permission Denied"}
        ).encode("utf-8")

        await send(
            {
                "type": "http.response.start",
                "status": 403,
                "headers": [
                    (b"content-type", b"application/json"),
                    (b"content-length", str(len(body)).encode()),
                ],
            }
        )

        await send(
            {
                "type": "http.response.body",
                "body": body,
            }
        )


class RequestLoggingMiddleware:
    

    def __init__(self, app: ASGIApp):
        self.app = app

    async def __call__(
        self,
        scope: Scope,
        receive: Receive,
        send: Send,
    ):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        request_id = str(uuid.uuid4())
        start = time.perf_counter()

        method = scope.get("method", "")
        path = scope.get("path", "")
        status_code = 500

        async def send_wrapper(message):
            nonlocal status_code

            if message["type"] == "http.response.start":
                status_code = message["status"]

                headers = list(message.get("headers", []))
                headers.append(
                    (b"x-request-id", request_id.encode())
                )

                process_time = time.perf_counter() - start
                headers.append(
                    (
                        b"x-process-time",
                        f"{process_time:.6f}".encode(),
                    )
                )

                message["headers"] = headers

            await send(message)

        await self.app(scope, receive, send_wrapper)

        process_time = time.perf_counter() - start

        print(
            f"[REQUEST] "
            f"request_id={request_id} "
            f"method={method} "
            f"path={path} "
            f"status={status_code} "
            f"process_time={process_time:.6f}s"
        )
