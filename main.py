import io
import zipfile
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import Response
from pdf2image import convert_from_bytes

app = FastAPI(title="PDF to PNG Converter")

@app.post("/convert")
async def convert_pdf_to_png(file: UploadFile = File(...)):
    if file.content_type != "application/pdf":
        raise HTTPException(status_code=400, detail="El archivo subido no es un PDF válido.")

    try:
        pdf_bytes = await file.read()
        images = convert_from_bytes(pdf_bytes, dpi=200, fmt="jpeg")
        
        zip_buffer = io.BytesIO()
        with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zip_file:
            for i, image in enumerate(images):
                img_byte_arr = io.BytesIO()
                image.save(img_byte_arr, format='JPEG')
                zip_file.writestr(f"pagina_{i+1}.jpg", img_byte_arr.getvalue())
        
        return Response(
            content=zip_buffer.getvalue(),
            media_type="application/zip",
            headers={"Content-Disposition": f"attachment; filename=imagenes_convertidas.zip"}
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ocurrió un error al procesar el PDF: {str(e)}")
