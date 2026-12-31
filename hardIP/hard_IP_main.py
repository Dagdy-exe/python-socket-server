import socket


class Request:
    method: str
    version: str
    uri: str

    def __init__(self, payload: bytes):
        (head, body) = payload.split(b"\r\n\r\n", 1)
        h = head.decode().split("\r\n")
        meta = h[0]
        # header_list = h[1:]
        method, uri, version = meta.split()
        self.method = method
        self.uri = uri
        self.version = version


class Response:
    def __init__(self, method: str, version: str, body: str, status: str = "200 OK"):
        self.method = method
        self.version = version
        self.body = body
        self.status = status

    def readyResponse(self):
        length = len(self.body.encode("utf-8"))
        response = (
            f"{self.version} {self.status}\r\n"
            f"Content-Length: {length}\r\n"
            "Content-Type: text/html; charset=utf-8\r\n"
            "Connection: keep-alive\r\n\r\n"
            f"{self.body}"
        )
        return response.encode("utf-8")


def home(req: Request):
    body = "<h1>Home Page</h1>"
    return Response(req.method, req.version, body)


def info(req: Request):
    body = "<h1>Help page</h1>"
    return Response(req.method, req.version, body)


def err404(req: Request):
    body = "<h1>404 Not Found</h1>"
    return Response(req.method, req.version, body, "404 Not Found")


ROUTES = {
    "/": home,
    "/info": info,
}

HOST = '127.0.0.1'
PORT = 8080

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
    s.bind((HOST, PORT))
    s.listen(1)
    conn, addr = s.accept()
    with conn:
        print('Connected by', addr)
        while True:
            data = conn.recv(1024)
            print(data)
            if not data:
                break
            req = Request(data)
            try:
                resp = ROUTES[req.uri](req)
            except KeyError:
                resp = err404(req)
            conn.sendall(resp.readyResponse())