"""Kich ban tai cho thi nghiem E9: moi nguoi dung ao gui gio hang that cua tap kiem thu toi POST /recommend.

Bien moi truong (notebook 02 dat san):
  BASKETREC_CARTS        tep JSON danh sach gio (results/api_benchmark_carts.json)
  BASKETREC_LATENCY_CSV  tep CSV ghi do tre tung yeu cau (phia may khach va phia may chu)
  BASKETREC_TOP_N        so goi y moi yeu cau
  BASKETREC_RECOMMEND_PATH  duong dan API goi y (api_benchmark.recommend_path)
  BASKETREC_WAIT_MIN, BASKETREC_WAIT_MAX   thoi gian nghi giua hai yeu cau cua mot nguoi dung (giay)
"""
import csv
import json
import os
import random
import time

from locust import HttpUser, between, events, task

with open(os.environ["BASKETREC_CARTS"], encoding="utf-8") as carts_file:
    CARTS = json.load(carts_file)
TOP_N = int(os.environ["BASKETREC_TOP_N"])
RECOMMEND_PATH = os.environ["BASKETREC_RECOMMEND_PATH"]
_csv_file = open(os.environ["BASKETREC_LATENCY_CSV"], "w", newline="", encoding="utf-8")
_writer = csv.writer(_csv_file)
_writer.writerow(["t", "client_ms", "server_ms", "ok"])


@events.request.add_listener
def record(request_type, name, response_time, response_length, response, context, exception, **kwargs):
    server_ms = ""
    if exception is None and response is not None and response.status_code == 200:
        try:
            server_ms = response.json()["latency_ms"]
        except ValueError:
            server_ms = ""
    _writer.writerow([round(time.time(), 3), response_time, server_ms, int(exception is None)])


@events.quitting.add_listener
def close_file(environment, **kwargs):
    _csv_file.close()


class Shopper(HttpUser):
    wait_time = between(float(os.environ["BASKETREC_WAIT_MIN"]), float(os.environ["BASKETREC_WAIT_MAX"]))

    @task
    def recommend(self):
        self.client.post(RECOMMEND_PATH, json={"cart_items": random.choice(CARTS), "top_n": TOP_N}, name=RECOMMEND_PATH)
