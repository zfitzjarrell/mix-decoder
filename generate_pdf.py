import markdown
from xhtml2pdf import pisa
import os

def convert_markdown_to_pdf(source_md, output_pdf):
    # 1. Read Markdown
    with open(source_md, 'r', encoding='utf-8') as f:
        text = f.read()

    # 2. Convert to HTML
    html_content = markdown.markdown(text, extensions=['tables'])

    # 3. Add CSS Styling for a "Pleasant" Look
    # Using specific font formatting, spacing, and colors.
    styled_html = f"""
    <html>
    <head>
    <style>
        @page {{
            size: letter;
            margin: 2cm;
            @frame footer_frame {{           
                -pdf-frame-content: footerContent;
                bottom: 1cm;
                margin-left: 2cm;
                margin-right: 2cm;
                height: 1cm;
            }}
        }}
        
        body {{
            font-family: Helvetica, sans-serif;
            font-size: 12pt;
            line-height: 1.6;
            color: #333333;
        }}
        
        h1 {{
            color: #2c3e50;
            font-size: 24pt;
            border-bottom: 2px solid #3498db;
            padding-bottom: 10px;
            margin-top: 0;
            margin-bottom: 20px;
        }}
        
        h2 {{
            color: #2980b9;
            font-size: 18pt;
            margin-top: 30px;
            margin-bottom: 15px;
            border-bottom: 1px solid #eee;
            padding-bottom: 5px;
        }}
        
        h3 {{
            color: #34495e;
            font-size: 14pt;
            margin-top: 20px;
            margin-bottom: 10px;
        }}
        
        p {{
            margin-bottom: 15px;
            text-align: justify;
        }}
        
        ul {{
            margin-bottom: 15px;
        }}
        
        li {{
            margin-bottom: 8px;
        }}
        
        table {{
            width: 100%;
            border-collapse: collapse;
            margin-top: 15px;
            margin-bottom: 20px;
        }}
        
        th {{
            background-color: #f2f2f2;
            color: #333;
            font-weight: bold;
            text-align: left;
            padding: 10px;
            border-bottom: 2px solid #ddd;
        }}
        
        td {{
            padding: 8px;
            border-bottom: 1px solid #eee;
        }}
        
        .footer {{
            color: #999;
            font-size: 10pt;
            text-align: center;
        }}
    </style>
    </head>
    <body>
        {html_content}
        
        <div id="footerContent" class="footer">
            Audio Analysis App Technical Summary
        </div>
    </body>
    </html>
    """

    # 4. Write PDF
    with open(output_pdf, "wb") as result_file:
        pisa_status = pisa.CreatePDF(
            styled_html,
            dest=result_file
        )

    if pisa_status.err:
        print(f"Error converting PDF: {pisa_status.err}")
    else:
        print(f"Successfully created: {output_pdf}")

if __name__ == "__main__":
    convert_markdown_to_pdf("README.md", "Audio_Analysis_Summary.pdf")
