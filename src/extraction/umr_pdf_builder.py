import os
import pymupdf

def create_legal_pdf(output_path, title_header, doc_number_text, menimbang_list, mengingat_list, diktum_dict, table_data=None, lampiran_title=None):
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    doc = pymupdf.open()
    
    # Page 1: SK Gubernur
    page = doc.new_page(width=595, height=842) # A4
    y = 50
    margin_left = 60
    content_width = 475
    
    # Kop & Title
    page.insert_textbox(pymupdf.Rect(margin_left, y, margin_left + content_width, y + 45), 
                        f"{title_header}\n{doc_number_text}", 
                        fontsize=10.5, fontname="helv", align=pymupdf.TEXT_ALIGN_CENTER)
    y += 55

    # Menimbang
    page.insert_textbox(pymupdf.Rect(margin_left, y, margin_left + 90, y + 20), "Menimbang :", fontsize=9, fontname="helv")
    y_menimbang = y
    for m in menimbang_list:
        text = f"{m[0]}. {m[1]}"
        r = pymupdf.Rect(margin_left + 95, y_menimbang, margin_left + content_width, y_menimbang + 40)
        page.insert_textbox(r, text, fontsize=8.5, fontname="helv")
        y_menimbang += 35
    y = y_menimbang + 10

    # Mengingat
    page.insert_textbox(pymupdf.Rect(margin_left, y, margin_left + 90, y + 20), "Mengingat :", fontsize=9, fontname="helv")
    y_mengingat = y
    for m in mengingat_list:
        text = f"{m[0]}. {m[1]}"
        r = pymupdf.Rect(margin_left + 95, y_mengingat, margin_left + content_width, y_mengingat + 32)
        page.insert_textbox(r, text, fontsize=8.5, fontname="helv")
        y_mengingat += 28
    y = y_mengingat + 10

    # Diktum
    page.insert_textbox(pymupdf.Rect(margin_left, y, margin_left + content_width, y + 30), 
                        "MEMUTUSKAN:\nMenetapkan :", 
                        fontsize=9.5, fontname="helv", align=pymupdf.TEXT_ALIGN_CENTER)
    y += 32

    for k, v in diktum_dict.items():
        if y > 760:
            page = doc.new_page(width=595, height=842)
            y = 50
        page.insert_textbox(pymupdf.Rect(margin_left, y, margin_left + 85, y + 20), f"{k} :", fontsize=8.5, fontname="helv")
        page.insert_textbox(pymupdf.Rect(margin_left + 85, y, margin_left + content_width, y + 42), v, fontsize=8.5, fontname="helv")
        y += 40

    # Lampiran Table (if any)
    if table_data:
        page_lamp = doc.new_page(width=595, height=842)
        y_tbl = 50
        if lampiran_title:
            page_lamp.insert_textbox(pymupdf.Rect(margin_left, y_tbl, margin_left + content_width, y_tbl + 45), 
                                     lampiran_title, fontsize=10, fontname="helv", align=pymupdf.TEXT_ALIGN_CENTER)
            y_tbl += 55

        headers = table_data['headers']
        rows = table_data['rows']
        col_widths = table_data.get('col_widths', [40, 240, 190])
        row_height = 20
        
        # Draw header row
        x = margin_left
        for i, h in enumerate(headers):
            page_lamp.insert_text((x + 5, y_tbl + 14), h, fontsize=8.5, fontname="helv")
            x += col_widths[i]
            
        y_current = y_tbl + row_height
        table_start_y = y_tbl
        
        for r_idx, row in enumerate(rows):
            if y_current > 780:
                # Close lines on current page
                total_w = sum(col_widths)
                for l_idx in range(int((y_current - table_start_y) / row_height) + 1):
                    ly = table_start_y + l_idx * row_height
                    page_lamp.draw_line(pymupdf.Point(margin_left, ly), pymupdf.Point(margin_left + total_w, ly))
                lx = margin_left
                for w in [0] + col_widths:
                    lx += w
                    page_lamp.draw_line(pymupdf.Point(lx, table_start_y), pymupdf.Point(lx, y_current))

                # New page
                page_lamp = doc.new_page(width=595, height=842)
                y_current = 50
                table_start_y = 50
                # re-insert header
                x = margin_left
                for i, h in enumerate(headers):
                    page_lamp.insert_text((x + 5, y_current + 14), h, fontsize=8.5, fontname="helv")
                    x += col_widths[i]
                y_current += row_height

            x = margin_left
            for i, cell in enumerate(row):
                page_lamp.insert_text((x + 5, y_current + 14), str(cell), fontsize=8.5, fontname="helv")
                x += col_widths[i]
            y_current += row_height

        # Close lines
        total_w = sum(col_widths)
        num_rows_page = int((y_current - table_start_y) / row_height)
        for l_idx in range(num_rows_page + 1):
            ly = table_start_y + l_idx * row_height
            page_lamp.draw_line(pymupdf.Point(margin_left, ly), pymupdf.Point(margin_left + total_w, ly))
        lx = margin_left
        for w in [0] + col_widths:
            lx += w
            page_lamp.draw_line(pymupdf.Point(lx, table_start_y), pymupdf.Point(lx, y_current))

    doc.save(output_path)
    doc.close()
    print(f"Generated: {output_path}")

print("Generator module ready.")
