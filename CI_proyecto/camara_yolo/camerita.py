from ultralytics import YOLO
import cv2
import psycopg2
import time
import threading
from flask import Flask, Response
from datetime import datetime


# =====================================
# FLASK
# =====================================

app = Flask(__name__)

ultimo_frame = None


def generar_video():

    global ultimo_frame

    while True:

        if ultimo_frame is None:

            time.sleep(0.01)

            continue

        ok, buffer = cv2.imencode(
            ".jpg",
            ultimo_frame
        )

        if not ok:
            continue

        frame_bytes = buffer.tobytes()

        yield (
            b"--frame\r\n"
            b"Content-Type: image/jpeg\r\n\r\n"
            + frame_bytes +
            b"\r\n"
        )

        time.sleep(0.03)


@app.route("/video_feed")
def video_feed():

    return Response(
        generar_video(),
        mimetype="multipart/x-mixed-replace; boundary=frame"
    )



# =====================================
# POSTGRES
# =====================================

conn = psycopg2.connect(

    host="localhost",
    database="yolo_database",
    user="postgres",
    password="admin"

)

cur = conn.cursor()



# =====================================
# YOLO
# =====================================

model = YOLO(
    "yolov8n.pt"
)



# =====================================
# CAMARA
# =====================================

url = "rtsp://admin:Admon369@10.10.39.11:554/Streaming/Channels/102"

cap = cv2.VideoCapture(url)



# =====================================
# FLASK THREAD
# =====================================

threading.Thread(

    target=lambda:

    app.run(

        host="0.0.0.0",

        port=5000,

        debug=False,

        use_reloader=False

    ),

    daemon=True

).start()



# =====================================
# VARIABLES TRACKING
# =====================================

ultimo_guardado = 0

ultimo_resumen = 0


historial = {}

contados = set()


personas_entrada = 0
personas_salida = 0

autos_entrada = 0
autos_salida = 0


fecha_proceso = datetime.now().date()



# LOOP -------------------------------------------------
while True:


    # RESET

    fecha_hoy = datetime.now().date()


    if fecha_hoy != fecha_proceso:


        personas_entrada = 0
        personas_salida = 0

        autos_entrada = 0
        autos_salida = 0


        historial.clear()

        contados.clear()


        fecha_proceso = fecha_hoy



    ret, frame = cap.read()


    if not ret:

        break



    frame = cv2.resize(
        frame,
        (640,480)
    )



    results = model.track(

        frame,

        persist=True,

        tracker="bytetrack.yaml",

        classes=[0,2],

        imgsz=416,

        conf=0.15,

        iou=0.40,

        verbose=False

    )



    annotated_frame = frame.copy()


    alto, ancho = annotated_frame.shape[:2]



    cv2.line(

        annotated_frame,

        (0,0),

        (ancho,alto),

        (0,0,255),

        3

    )



    if results[0].boxes.id is not None:


        ids = results[0].boxes.id.cpu().numpy()

        clases = results[0].boxes.cls.cpu().numpy()

        cajas = results[0].boxes.xyxy.cpu().numpy()



        for track_id, cls, box in zip(ids, clases, cajas):


            track_id = int(track_id)

            clase = int(cls)



            x1,y1,x2,y2 = map(int,box)



            cv2.rectangle(

                annotated_frame,

                (x1,y1),

                (x2,y2),

                (0,255,0),

                2

            )



            cv2.putText(

                annotated_frame,

                f"ID:{track_id}",

                (x1,y1-10),

                cv2.FONT_HERSHEY_SIMPLEX,

                0.7,

                (0,255,255),

                2

            )



            centro_x = (x1+x2)//2

            centro_y = (y1+y2)//2



            posicion = centro_y - (alto/ancho)*centro_x



            if track_id not in historial:

                historial[track_id]=posicion

                continue



            previo = historial[track_id]



            if track_id not in contados:



                if previo < 0 and posicion >=0:


                    if clase == 0:

                        personas_entrada +=1


                    elif clase ==2:

                        autos_entrada +=1



                    contados.add(track_id)



                elif previo >0 and posicion <=0:



                    if clase ==0:

                        personas_salida +=1


                    elif clase ==2:

                        autos_salida +=1



                    contados.add(track_id)



            historial[track_id]=posicion



    ultimo_frame = annotated_frame.copy()



    # =====================================
    # GUARDADO TIEMPO REAL CADA 5 SEGUNDOS
    # =====================================

    ahora=time.time()


    if ahora-ultimo_guardado >=5:


        cur.execute(

        """

        INSERT INTO detecciones

        (

        personas_entrada,

        personas_salida,

        autos_entrada,

        autos_salida

        )


        VALUES

        (%s,%s,%s,%s)

        """,

        (

        personas_entrada,

        personas_salida,

        autos_entrada,

        autos_salida

        )

        )


        conn.commit()


        ultimo_guardado=ahora



    # ACTUALIZAR RESUMEN --------------------------------

    if ahora-ultimo_resumen >=60:


        cur.execute(

        """

        INSERT INTO resumen_diario

        (

        fecha,

        personas_entrada,

        personas_salida,

        autos_entrada,

        autos_salida

        )


        VALUES

        (

        CURRENT_DATE,

        %s,

        %s,

        %s,

        %s

        )


        ON CONFLICT(fecha)

        DO UPDATE SET


        personas_entrada = EXCLUDED.personas_entrada,

        personas_salida = EXCLUDED.personas_salida,

        autos_entrada = EXCLUDED.autos_entrada,

        autos_salida = EXCLUDED.autos_salida


        """,

        (

        personas_entrada,

        personas_salida,

        autos_entrada,

        autos_salida

        )

        )


        conn.commit()


        ultimo_resumen=ahora




cap.release()

cur.close()

conn.close()

cv2.destroyAllWindows()
