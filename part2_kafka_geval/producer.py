import argparse

from kafka import KafkaProducer

from shared import BOOTSTRAP_SERVERS, TOPIC_INBOX, dumps, make_payload, new_correlation_id


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--question", required=True, help="Question to send to inbox topic")
    args = parser.parse_args()

    correlation_id = new_correlation_id()
    payload = make_payload(
        role="producer",
        correlation_id=correlation_id,
        question=args.question,
        content=args.question,
    )

    producer = KafkaProducer(bootstrap_servers=BOOTSTRAP_SERVERS)
    producer.send(TOPIC_INBOX, dumps(payload))
    producer.flush()
    producer.close()

    print("Sent question to topic:", TOPIC_INBOX)
    print("correlation_id:", correlation_id)
    print("question:", args.question)


if __name__ == "__main__":
    main()
