import fitz  # PyMuPDF
import os


def extract_images_with_page(pdf_path):

    # open PDF
    doc = fitz.open(pdf_path)

    images = []

    # ensure output folder exists
    output_folder = "generated_ppts"
    os.makedirs(output_folder, exist_ok=True)

    # loop through pages
    for page_index in range(len(doc)):

        page = doc[page_index]

        # get ALL images properly
        image_list = page.get_images(full=True)

        # skip if no images
        if not image_list:
            continue

        for img_index, img in enumerate(image_list):

            try:
                xref = img[0]

                base_image = doc.extract_image(xref)
                image_bytes = base_image["image"]
                image_ext = base_image["ext"]

                # unique file name (VERY IMPORTANT FIX)
                image_path = os.path.join(
                    output_folder,
                    f"img_{page_index}_{img_index}.{image_ext}"
                )

                # save image
                with open(image_path, "wb") as f:
                    f.write(image_bytes)

                # store mapping
                images.append({
                    "page": page_index,
                    "path": image_path
                })

            except Exception as e:
                print(f"Error extracting image on page {page_index}: {e}")

    return images