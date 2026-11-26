import os
import psycopg2

def get_db_connection():

    conn = psycopg2.connect(
        host="localhost",
        database="universityCloud",
        user="postgres",
        password="1m2o3u4a5a6d",
        port="5432"
    )

    return conn