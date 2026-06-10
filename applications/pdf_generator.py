import os
from io import BytesIO
from django.template.loader import render_to_string
from django.conf import settings
from django.utils.timezone import now
from weasyprint import HTML, CSS
from weasyprint.text.fonts import FontConfiguration

def generate_contract(application):
    client = application.client
    context = {
        'application': application,
        'service_type_display': application.get_service_type_display(),
        'created_at': now(),
        'amount': application.amount,
        'destination_country': application.destination_country or 'не указана',
        'client_full_name': client.get_full_name(),
        'passport_series': client.passport_series,
        'passport_number': client.passport_number,
        'passport_issued_by': client.passport_issued_by,
        'passport_issued_date': client.passport_issued_date.strftime('%d.%m.%Y') if client.passport_issued_date else '',
        'client_address': client.address or 'не указан',
    }
    html_string = render_to_string('pdf/contract.html', context)

    font_config = FontConfiguration()
    pdf_file = BytesIO()
    HTML(string=html_string, base_url=settings.BASE_DIR).write_pdf(
        pdf_file,
        stylesheets=[CSS(string='@page { size: A4; margin: 1.2cm; }')],
        font_config=font_config
    )
    pdf_content = pdf_file.getvalue()
    pdf_file.close()

    filename = f"contract_{application.id}_{now().strftime('%Y%m%d_%H%M%S')}.pdf"
    contracts_dir = os.path.join(settings.BASE_DIR, 'contracts')
    os.makedirs(contracts_dir, exist_ok=True)
    filepath = os.path.join(contracts_dir, filename)
    with open(filepath, 'wb') as f:
        f.write(pdf_content)
    return filepath