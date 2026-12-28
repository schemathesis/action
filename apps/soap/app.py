import pathlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from xml.etree import ElementTree
from xml.sax.saxutils import escape

WSDL = (pathlib.Path(__file__).parent / "greeter.wsdl").read_bytes()
ENVELOPE = '<soap:Envelope xmlns:soap="http://schemas.xmlsoap.org/soap/envelope/"><soap:Body>{}</soap:Body></soap:Envelope>'
REPLY = '<SayHelloResponse xmlns="urn:greeter"><message>Hello, {}</message></SayHelloResponse>'
FAULT = "<soap:Fault><faultcode>soap:Client</faultcode><faultstring>Expected `SayHello`</faultstring></soap:Fault>"


class Greeter(BaseHTTPRequestHandler):
    def do_GET(self):
        self.reply(200, WSDL)

    def do_POST(self):
        data = self.rfile.read(int(self.headers.get("Content-Length", 0)))
        try:
            name = ElementTree.fromstring(data).find(".//{urn:greeter}SayHello/{urn:greeter}name")
        except ElementTree.ParseError:
            name = None
        if name is None:
            self.reply(500, ENVELOPE.format(FAULT).encode())
        else:
            # A literal carriage return would be read back as a line feed
            text = escape(name.text or "", {"\r": "&#13;"})
            self.reply(200, ENVELOPE.format(REPLY.format(text)).encode())

    def reply(self, status, body):
        self.send_response(status)
        self.send_header("Content-Type", "text/xml; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


ThreadingHTTPServer(("127.0.0.1", 5002), Greeter).serve_forever()
