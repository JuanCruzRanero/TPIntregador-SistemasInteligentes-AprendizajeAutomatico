import json
import os
from pathlib import Path
import cv2
import numpy as np

BASE_DIR = Path(__file__).resolve().parent

RUTAS_POSIBLES = [
    BASE_DIR / "frontend-simulador" / "public" / "video_indio.mp4",
    BASE_DIR / "public" / "video_indio.mp4",
    BASE_DIR / "frontend" / "public" / "video_indio.mp4",
    BASE_DIR / "video_indio.mp4",
]

SALIDA_JSON = BASE_DIR / "analisis_avatar_cv.json"


def _encontrar_video() -> Path | None:
    for ruta in RUTAS_POSIBLES:
        if ruta.exists() and ruta.is_file():
            return ruta
    return None


def _intentar_mp_facemesh():
    try:
        import mediapipe as mp

        if hasattr(mp, "solutions") and hasattr(mp.solutions, "face_mesh"):
            return mp.solutions.face_mesh.FaceMesh(
                static_image_mode=False,
                max_num_faces=1,
                refine_landmarks=True,
                min_detection_confidence=0.5,
                min_tracking_confidence=0.5,
            )
    except Exception:
        pass
    return None


def _calcular_mar_labios(landmarks, ancho: int, alto: int) -> float:
    sup = landmarks[13]
    inf = landmarks[14]
    izq = landmarks[61]
    der = landmarks[291]

    y_sup, y_inf = sup.y * alto, inf.y * alto
    x_izq, x_der = izq.x * ancho, der.x * ancho

    apertura_vert = abs(y_inf - y_sup)
    ancho_boca = max(abs(x_der - x_izq), 1.0)
    return float(apertura_vert / ancho_boca)


def analizar_video_avatar(ruta_video: str | Path | None = None) -> dict:
    ruta = Path(ruta_video) if ruta_video else _encontrar_video()
    if ruta is None or not ruta.exists():
        raise FileNotFoundError(
            "No encontré video_indio.mp4 en frontend-simulador/public/ ni en las rutas esperadas."
        )

    cap = cv2.VideoCapture(str(ruta))
    if not cap.isOpened():
        raise RuntimeError(f"No se pudo abrir el video: {ruta}")

    fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    face_mesh = _intentar_mp_facemesh()

    gris_anterior = None
    registros = []
    idx = 0

    while True:
        ok, frame = cap.read()
        if not ok:
            break

        alto, ancho, _ = frame.shape
        tiempo_seg = round(idx / fps, 3)
        metodo = "opencv_diff"
        valor_metrica = 0.0
        boca_activa = False

        if face_mesh is not None:
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            res = face_mesh.process(rgb)
            if res.multi_face_landmarks:
                metodo = "mediapipe_mar"
                mar = _calcular_mar_labios(res.multi_face_landmarks[0].landmark, ancho, alto)
                valor_metrica = round(mar, 4)
                boca_activa = mar > 0.14

        if metodo == "opencv_diff":
            roi = frame[int(alto * 0.45) : int(alto * 0.85), int(ancho * 0.25) : int(ancho * 0.75)]
            gris = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
            gris = cv2.GaussianBlur(gris, (7, 7), 0)
            if gris_anterior is not None and gris_anterior.shape == gris.shape:
                diff = cv2.absdiff(gris_anterior, gris)
                energia = float(np.mean(diff))
                valor_metrica = round(energia, 4)
                boca_activa = energia > 0.2
            gris_anterior = gris

        registros.append(
            {
                "frame": idx,
                "tiempo_seg": tiempo_seg,
                "metodo": metodo,
                "metrica": valor_metrica,
                "boca_activa": boca_activa,
            }
        )
        idx += 1

    cap.release()
    if face_mesh is not None:
        face_mesh.close()

    activos = sum(1 for r in registros if r["boca_activa"])
    resumen = {
        "video": str(ruta),
        "fps": round(fps, 2),
        "frames_analizados": len(registros),
        "frames_declarados": total_frames,
        "frames_boca_activa": activos,
        "ratio_boca_activa": round(activos / len(registros), 4) if registros else 0.0,
        "muestra_frames": registros[:30],
    }

    with open(SALIDA_JSON, "w", encoding="utf-8") as f:
        json.dump(resumen, f, indent=2, ensure_ascii=False)

    return resumen


if __name__ == "__main__":
    datos = analizar_video_avatar()
    print(
        f"Video: {datos['video']} | FPS: {datos['fps']} | "
        f"Frames: {datos['frames_analizados']} | Boca activa: {datos['ratio_boca_activa']*100:.1f}%"
    )
    print(f"Guardado en {SALIDA_JSON}")