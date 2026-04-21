PART 2 RUN ORDER

1) Start Kafka via Docker:
   docker compose up -d

2) Install Python deps (inside HW10 .venv):
   /Users/sawanttej/Desktop/HW10/.venv/bin/pip install -r requirements.txt

3) Make sure Ollama is running and model is available:
   ollama pull llama3.1:8b

4) Start 3 consumers in separate terminals:
   /Users/sawanttej/Desktop/HW10/.venv/bin/python planner.py
   /Users/sawanttej/Desktop/HW10/.venv/bin/python writer.py
   /Users/sawanttej/Desktop/HW10/.venv/bin/python reviewer.py

5) Send test question #1 (new terminal):
   /Users/sawanttej/Desktop/HW10/.venv/bin/python producer.py --question "How does Apache Kafka handle message delivery, fault tolerance, and scalability?"
   -> copy printed correlation_id

6) Run GEval for question #1:
   /Users/sawanttej/Desktop/HW10/.venv/bin/python evaluator.py --correlation-id <id_from_producer>

7) Send test question #2:
   /Users/sawanttej/Desktop/HW10/.venv/bin/python producer.py --question "What is agentic AI?"
   -> copy printed correlation_id

8) Run GEval for question #2:
   /Users/sawanttej/Desktop/HW10/.venv/bin/python evaluator.py --correlation-id <id_from_producer>
