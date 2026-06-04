
# Task 2 : to verify two faces whether they are same or different
from fastapi import FastAPI, File, UploadFile, HTTPException
import uvicorn

# library for face detection, embedding, comparison
from deepface import DeepFace


import tempfile   
import os        
import shutil     

app = FastAPI(
    title="Face Authentication",
    description=(
        "Upload two face images to check if they belong to the same person. "
        "It returns a similarity score and bounding boxes for detected faces."
    ),
    version="1.0.0",
)


#  saving uploaded image to a temp file

async def save_upload(upload: UploadFile) -> str:
    
    # Keeping original  extension 
    suffix = os.path.splitext(upload.filename or "image.jpg")[1] or ".jpg"

    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=suffix)

    try:
        shutil.copyfileobj(upload.file, tmp)
    finally:
        tmp.close()  

    return tmp.name  # return the full path of image

@app.post("/verify_face")
async def verify_faces(
    image1: UploadFile = File(..., description="First face image (JPG or PNG)"),
    image2: UploadFile = File(..., description="Second face image (JPG or PNG)"),
):

    # Saving both uploaded images to temp file 
    path1 = await save_upload(image1)
    path2 = await save_upload(image2)

    try:
        #DeepFace verification, 
        # will detect faces in both images then extracts a 512-number embedding 
        # for each face and computes the cosine distance between the two embeddings
    
        result = DeepFace.verify(
            img1_path=path1,
            img2_path=path2,
            model_name="VGG-Face",
            detector_backend="ssd",  # detect faces
            enforce_detection=True, # raise error if if no face found
            distance_metric="cosine",#using cosine similarity
        )

        # Extracting  results
        # Converting distance to 0-1 similarity score
        # if distance=0 then similarity=1.0  --exact match
        # distance=0.4 then similarity=0.6  --borderline
        # distance=1.0  ,similarity=0.0  -- different
        similarity_score = round(1.0 - result["distance"], 4)

        verifi_label = "same person" if result["verified"] else "different person"

        # to extract bounding boxes (x, y, w, h = top-left corner + width + height)
        areas = result.get("facial_areas", {})
        face1_bbox = areas.get("img1")  
        face2_bbox = areas.get("img2")

        # final response
        return {
            "result": verifi_label,
            "verified": result["verified"],
            "similarity_score": similarity_score,
            "distance": round(result["distance"], 4),
            "threshold": result["threshold"],
            "model_used": result.get("model", "VGG-Face"),
            "face1_bbox": face1_bbox,
            "face2_bbox": face2_bbox,
        }
    # handeling exceptions
    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=f"Face detection failed: {str(e)}",
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Try again, {str(e)}",
        )

    finally:
    
        for path in [path1, path2]:
            if os.path.exists(path):
                os.remove(path)



if __name__ == "__main__":
  
    uvicorn.run("Task2:app", host="0.0.0.0", port=8000, reload=False)
