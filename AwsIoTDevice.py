import ssl
import time
import random
import paho.mqtt.client as mqtt
import os


BROKER_HOST = "aba2vahvzvplv-ats.iot.ap-south-1.amazonaws.com"
BROKER_PORT = 8883
TOPIC = "test/topic"
CLIENT_ID = "CLSS-GATEWAY-1"


CERT_DIR = os.getenv("CERT_DIR", "/certs")
print(f"CERT_DIR: {CERT_DIR}")
CA_CERT_PATH = f"{CERT_DIR}/AmazonRootCA1.pem"
CLIENT_CERT_PATH = f"{CERT_DIR}/clss-gateway-1-certificate.pem.crt"
CLIENT_KEY_PATH = f"{CERT_DIR}/clss-gateway-1-private.pem.key"

CLIENT_KEY_PASSWORD = None                # set if client.key is encrypted


def on_connect(client, userdata, flags, rc, properties=None):
    print(f"Connected with result code {rc}")
    client.subscribe(TOPIC, qos=1)


def on_message(client, userdata, msg):
    print(f"Received on [{msg.topic}]: {msg.payload.decode()}")


def on_disconnect(client, userdata, rc, properties=None):
    print(f"Disconnected with result code {rc}")


def build_ssl_context():
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    context.minimum_version = ssl.TLSVersion.TLSv1_2

    # Truststore equivalent: verify broker's certificate against our CA
    context.load_verify_locations(cafile=CA_CERT_PATH)
    context.verify_mode = ssl.CERT_REQUIRED
    context.check_hostname = True  # verifies broker cert CN/SAN matches BROKER_HOST

    # Keystore equivalent: our client identity (private key + cert)
    context.load_cert_chain(
        certfile=CLIENT_CERT_PATH,
        keyfile=CLIENT_KEY_PATH,
        password=CLIENT_KEY_PASSWORD,
    )

    return context


def main():
    client = mqtt.Client(client_id=CLIENT_ID, protocol=mqtt.MQTTv311)
    client.on_connect = on_connect
    client.on_message = on_message
    client.on_disconnect = on_disconnect

    ssl_context = build_ssl_context()
    client.tls_set_context(ssl_context)

    client.connect(BROKER_HOST, BROKER_PORT, keepalive=60)
    client.loop_start()

    time.sleep(1)  # give it a moment to connect
    client.publish(TOPIC, payload="Hello over mTLS", qos=1)

    time.sleep(2)
    #client.loop_stop()
    #client.disconnect()

    while True:
        time.sleep(5)
        client.publish(TOPIC, payload=random.randint(1,100), qos=1)



if __name__ == "__main__":
    main()