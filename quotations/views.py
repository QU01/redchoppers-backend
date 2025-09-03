from django.http import HttpResponse, Http404
from django.shortcuts import get_object_or_404
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image, PageTemplate, Frame
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch, cm
from reportlab.pdfgen import canvas
from reportlab.graphics.shapes import Drawing, Circle
from reportlab.graphics import renderPDF
from datetime import datetime
import os
from django.conf import settings
from reportlab.platypus.doctemplate import PageTemplate, BaseDocTemplate
from PIL import Image as PILImage

from .models import Quotation, QuotationHistory


class HeaderCanvas(canvas.Canvas):
    """Custom canvas to add header image with overlay text"""
    
    def __init__(self, *args, **kwargs):
        self.quotation = kwargs.pop('quotation', None)
        super().__init__(*args, **kwargs)
    
    def showPage(self):
        # Add header image and text overlay
        self._draw_header()
        super().showPage()
    
    def _draw_header(self):
        """Draw the header image with overlay text"""
        if not self.quotation:
            return
            
        # Get image path
        image_path = os.path.join(settings.BASE_DIR, 'static', 'ReChoppersCover.jpg')
        
        if not os.path.exists(image_path):
            # If image doesn't exist, just draw a colored rectangle with default height
            header_height = 6*cm  # Default height
            self.setFillColor(colors.Color(0.2, 0.3, 0.4))
            self.rect(0, A4[1] - header_height, A4[0], header_height, fill=1)
            self.header_height = header_height  # Store for text positioning
        else:
            # Calculate proper header height based on image aspect ratio
            try:
                # Get original image dimensions
                with PILImage.open(image_path) as pil_img:
                    img_width, img_height = pil_img.size
                
                # Calculate the height needed to maintain aspect ratio when filling page width
                page_width = A4[0]
                aspect_ratio = img_height / img_width
                calculated_height = page_width * aspect_ratio
                
                # Set reasonable limits for header height (min 5cm, max 8cm)
                min_header_height = 5*cm
                max_header_height = 8*cm
                header_height = max(min_header_height, min(calculated_height, max_header_height))
                
                # Store header height for text positioning
                self.header_height = header_height
                
                # Draw the image to fill the entire width - FORCE full width coverage
                self.drawImage(
                    image_path,
                    0, A4[1] - header_height,  # x=0 (absolute left edge), y=top minus header height
                    width=A4[0],  # Full width of page (no margins)
                    height=header_height,  # Calculated height to preserve aspect ratio
                    preserveAspectRatio=False,  # DISABLE to force complete width fill
                    mask='auto'  # Handle transparency if any
                )
                
            except Exception as e:
                # If there's any error with the image, draw a fallback header
                header_height = 6*cm  # Default height
                self.header_height = header_height
                self.setFillColor(colors.Color(0.2, 0.3, 0.4))
                self.rect(0, A4[1] - header_height, A4[0], header_height, fill=1)
        
        # Add overlay text directly on the image
        self._draw_header_text()
    
    def _draw_header_text(self):
        """Draw overlay text on the header with enhanced readability"""
        
        def draw_text_with_shadow(x, y, text, font_name, font_size, text_color=colors.white, shadow_color=colors.black):
            """Draw text with shadow for better readability on image backgrounds"""
            # Draw shadow (slightly offset)
            self.setFont(font_name, font_size)
            self.setFillColor(shadow_color)
            self.drawRightString(x - 1, y - 1, text)
            
            # Draw main text
            self.setFillColor(text_color)
            self.drawRightString(x, y, text)
        
        # Get header height (stored from _draw_header)
        header_height = getattr(self, 'header_height', 6*cm)
        
        # Calculate text positions dynamically based on header height
        top_y = A4[1]
        margin_from_top = 1.2*cm  # Increased from 0.5cm to move text lower
        line_spacing = 0.4*cm
        
        # Start with quote information (removed company name)
        y_pos = top_y - margin_from_top
        draw_text_with_shadow(
            A4[0] - 0.5*cm, y_pos,
            f"COTIZACIÓN {self.quotation.quote_number}",
            "Helvetica-Bold", 12,
            text_color=colors.white
        )
        
        y_pos -= line_spacing
        draw_text_with_shadow(
            A4[0] - 0.5*cm, y_pos,
            f"Vuelo: {self.quotation.flight_number}",
            "Helvetica", 10,
            text_color=colors.Color(0.9, 0.9, 0.9)
        )
        
        y_pos -= line_spacing
        draw_text_with_shadow(
            A4[0] - 0.5*cm, y_pos,
            f"Fecha: {self.quotation.created_at.strftime('%d/%m/%Y')}",
            "Helvetica", 10,
            text_color=colors.Color(0.9, 0.9, 0.9)
        )
        
        # Client name (truncate if too long)
        client_name = self.quotation.client.name
        if len(client_name) > 25:
            client_name = client_name[:22] + "..."
        
        y_pos -= line_spacing
        draw_text_with_shadow(
            A4[0] - 0.5*cm, y_pos,
            f"Cliente: {client_name}",
            "Helvetica", 10,
            text_color=colors.Color(0.9, 0.9, 0.9)
        )
        
        # Total amount in WHITE, with more spacing to prevent overlap
        y_pos -= line_spacing * 1.2  # Increased spacing to prevent overlap
        draw_text_with_shadow(
            A4[0] - 0.5*cm, y_pos,
            f"${self.quotation.total_cost_mxn:,.2f} MXN",
            "Helvetica-Bold", 14,
            text_color=colors.white,
            shadow_color=colors.Color(0.2, 0.2, 0.2)
        )


def generate_quotation_pdf(request, quotation_id):
    try:
        quotation = get_object_or_404(Quotation, id=quotation_id)
        
        # Create the HttpResponse object with PDF headers
        response = HttpResponse(content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="Cotizacion_{quotation.quote_number}.pdf"'
        
        # Create custom document template with header space
        class CustomDocTemplate(BaseDocTemplate):
            def __init__(self, filename, quotation, **kwargs):
                self.quotation = quotation
                self.actual_header_height = None
                super().__init__(filename, **kwargs)
                
            def build(self, story, canvasmaker=HeaderCanvas):
                # Calculate actual header height before building
                image_path = os.path.join(settings.BASE_DIR, 'static', 'ReChoppersCover.jpg')
                if os.path.exists(image_path):
                    try:
                        with PILImage.open(image_path) as pil_img:
                            img_width, img_height = pil_img.size
                        page_width = A4[0]
                        aspect_ratio = img_height / img_width
                        calculated_height = page_width * aspect_ratio
                        min_header_height = 5*cm
                        max_header_height = 8*cm
                        self.actual_header_height = max(min_header_height, min(calculated_height, max_header_height))
                    except:
                        self.actual_header_height = 6*cm
                else:
                    self.actual_header_height = 6*cm
                
                # Recreate frame with correct header height
                frame = Frame(
                    2*cm, 2*cm,  # left margin, bottom margin
                    A4[0] - 4*cm, A4[1] - self.actual_header_height - 2*cm,  # width, height (reduced by actual header space)
                    leftPadding=0, rightPadding=0, 
                    topPadding=0, bottomPadding=0
                )
                template = PageTemplate(id='main', frames=[frame])
                self.pageTemplates = [template]  # Replace the template
                
                # Pass quotation to canvas
                def make_canvas(*args, **kwargs):
                    kwargs['quotation'] = self.quotation
                    return canvasmaker(*args, **kwargs)
                super().build(story, canvasmaker=make_canvas)
        
        # Create the PDF object with custom template (frame is created inside)
        doc = CustomDocTemplate(response, quotation, pagesize=A4)
        
        story = []
        
        # Get styles
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            spaceAfter=30,
            alignment=1,  # Center alignment
            textColor=colors.Color(0.8, 0.1, 0.1)  # Red color
        )
        
        heading_style = ParagraphStyle(
            'CustomHeading',
            parent=styles['Heading2'],
            fontSize=16,
            spaceBefore=20,
            spaceAfter=10,
            textColor=colors.Color(0.2, 0.2, 0.2)
        )
        
        # Company tagline and quote info (header image contains the main title)
        story.append(Paragraph("Servicios de transporte aéreo ejecutivo premium en México", styles['Normal']))
        story.append(Spacer(1, 10))
        
        # Quote details
        quote_info = [
            ['Válida hasta:', quotation.valid_until.strftime('%d/%m/%Y')],
            ['Estado:', quotation.status],
            ['Tipo de vuelo:', 'Redondo' if quotation.is_round_trip else 'Sencillo'],
        ]
        quote_table = Table(quote_info, colWidths=[2*inch, 4*inch])
        quote_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ]))
        story.append(quote_table)
        story.append(Spacer(1, 20))
        
        # Client information
        story.append(Paragraph("INFORMACIÓN DEL CLIENTE", heading_style))
        client_data = [
            ['Nombre:', quotation.client.name],
            ['Empresa:', quotation.client.company or 'N/A'],
            ['Email:', quotation.client.email],
            ['Teléfono:', quotation.client.phone],
            ['Ciudad:', quotation.client.city or 'N/A'],
        ]
        client_table = Table(client_data, colWidths=[2*inch, 4*inch])
        client_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ]))
        story.append(client_table)
        story.append(Spacer(1, 20))
        
        # Flight details
        story.append(Paragraph("DETALLES DEL VUELO", heading_style))
        
        # Get waypoints for route information
        waypoints = quotation.waypoints.all().order_by('order')
        route_info = " → ".join([f"{wp.heliport.name} ({wp.heliport.code})" for wp in waypoints])
        if quotation.is_round_trip and waypoints:
            route_info += f" → {waypoints[0].heliport.name} ({waypoints[0].heliport.code})"
        
        flight_data = [
            ['Ruta:', route_info],
            ['Aeronave:', f"{quotation.helicopter.helicopter_model.manufacturer} {quotation.helicopter.helicopter_model.name}"],
            ['Matrícula:', quotation.helicopter.registration],
            ['Pasajeros:', str(quotation.passengers)],
            ['Comandante:', quotation.pilot_name],
            ['Condiciones:', quotation.weather_conditions],
        ]
        flight_table = Table(flight_data, colWidths=[2*inch, 4*inch])
        flight_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ]))
        story.append(flight_table)
        story.append(Spacer(1, 20))
        
        # Flight metrics
        story.append(Paragraph("MÉTRICAS DE VUELO", heading_style))
        metrics_data = [
            ['Distancia:', f"{quotation.distance_km} km ({quotation.distance_miles} mi)"],
            ['Tiempo de vuelo:', f"{quotation.flight_time_hours} hrs ({quotation.flight_time_minutes} min)"],
            ['Combustible:', f"{quotation.fuel_liters} L ({quotation.fuel_gallons} gal)"],
            ['Velocidad crucero:', f"{quotation.helicopter.effective_cruise_speed_kmh} km/h"],
            ['Consumo combustible:', f"{quotation.helicopter.effective_fuel_consumption_lph} L/h"],
        ]
        metrics_table = Table(metrics_data, colWidths=[2*inch, 4*inch])
        metrics_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ]))
        story.append(metrics_table)
        story.append(Spacer(1, 20))
        
        # Extras section (if any)
        extras = quotation.extras.all()
        if extras:
            story.append(Paragraph("EXTRAS Y SERVICIOS ADICIONALES", heading_style))
            extras_data = []
            total_extras = 0
            
            for extra in extras:
                price_per_item = extra.precio_unitario_mxn
                total_price = extra.precio_total_mxn
                total_extras += float(total_price)
                
                description = f"{extra.extra.nombre}"
                if extra.cantidad > 1:
                    description += f" (x{extra.cantidad})"
                
                price_type = "por pasajero" if extra.extra.es_por_pasajero else "por vuelo"
                price_info = f"${price_per_item:,.2f} MXN {price_type}"
                
                extras_data.append([description, price_info, f"${total_price:,.2f} MXN"])
            
            # Add total extras row
            extras_data.append(['', 'SUBTOTAL EXTRAS:', f"${total_extras:,.2f} MXN"])
            
            extras_table = Table(extras_data, colWidths=[2.5*inch, 2*inch, 1.5*inch])
            extras_table.setStyle(TableStyle([
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('ALIGN', (2, 0), (2, -1), 'RIGHT'),
                ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                ('FONTNAME', (0, 0), (-1, -2), 'Helvetica'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
                # Subtotal row styling
                ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
                ('LINEABOVE', (0, -1), (-1, -1), 1, colors.Color(0.5, 0.5, 0.5)),
                ('TEXTCOLOR', (2, -1), (2, -1), colors.Color(0.8, 0.1, 0.1)),
            ]))
            story.append(extras_table)
            story.append(Spacer(1, 20))
        
        # Cost breakdown
        story.append(Paragraph("DESGLOSE DE COSTOS", heading_style))
        cost_data = [
            ['Costo base de vuelo:', f"${quotation.base_flight_cost:,.2f} MXN"],
            ['Costo de combustible:', f"${quotation.fuel_cost_mxn:,.2f} MXN"],
            ['Multiplicador por pasajeros:', f"{quotation.passenger_multiplier}x"],
            ['Costo por pasajero:', f"${quotation.cost_per_passenger:,.2f} MXN"],
            ['', ''],
            ['TOTAL:', f"${quotation.total_cost_mxn:,.2f} MXN"],
        ]
        cost_table = Table(cost_data, colWidths=[3*inch, 3*inch])
        cost_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            # Total row styling
            ('FONTSIZE', (0, -1), (-1, -1), 14),
            ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
            ('TEXTCOLOR', (0, -1), (-1, -1), colors.Color(0.8, 0.1, 0.1)),
            ('LINEABOVE', (0, -1), (-1, -1), 2, colors.Color(0.8, 0.1, 0.1)),
        ]))
        story.append(cost_table)
        story.append(Spacer(1, 30))
        
        # Services included
        story.append(Paragraph("SERVICIOS INCLUIDOS", heading_style))
        services = [
            "• Plan de vuelo IFR/VFR profesional",
            "• Combustible premium Jet A-1",
            "• Piloto certificado DGAC con más de 5,000 horas de vuelo",
            "• Seguro de responsabilidad civil",
            "• Servicios de tierra en helipuertos",
            "• Coordinación con control de tráfico aéreo",
            "• Servicio ejecutivo personalizado 24/7"
        ]
        
        for service in services:
            story.append(Paragraph(service, styles['Normal']))
        story.append(Spacer(1, 20))
        
        # Terms and conditions
        story.append(Paragraph("TÉRMINOS Y CONDICIONES", heading_style))
        terms = [
            "• Cotización válida por 30 días desde la fecha de emisión",
            "• Precios en pesos mexicanos (MXN)",
            "• Se requiere confirmación 24 horas antes del vuelo",
            "• Cancelaciones con menos de 12 horas tienen cargo del 50%",
            "• Vuelos sujetos a condiciones meteorológicas",
            "• Red Choppers se reserva el derecho de cambiar aeronave por razones operacionales"
        ]
        
        for term in terms:
            story.append(Paragraph(term, styles['Normal']))
        story.append(Spacer(1, 30))
        
        # Signature section
        story.append(Paragraph("Atentamente,", styles['Normal']))
        story.append(Spacer(1, 20))
        
        # Add signature image
        signature_path = os.path.join(settings.BASE_DIR, 'static', 'signature.png')
        if os.path.exists(signature_path):
            signature_img = Image(signature_path, width=4*cm, height=2*cm)
            story.append(signature_img)
        story.append(Spacer(1, 10))
        
        # Director name and title
        director_style = ParagraphStyle(
            'Director',
            parent=styles['Normal'],
            fontSize=10,
            fontName='Helvetica-Bold'
        )
        story.append(Paragraph("Lic. Mario Ontiveros Escobedo", director_style))
        story.append(Paragraph("Director General", styles['Normal']))
        story.append(Spacer(1, 30))
        
        # Footer
        story.append(Paragraph("Red Choppers - Executive Charter Services", styles['Normal']))
        story.append(Paragraph("Operador Aéreo Certificado DGAC", styles['Normal']))
        story.append(Paragraph("contacto@redchoppers.com | +52 55 1234 5678", styles['Normal']))
        
        # Build PDF
        doc.build(story)
        
        # Update quotation status
        quotation.pdf_generated = True
        quotation.save()
        
        # Create history entry
        QuotationHistory.objects.create(
            quotation=quotation,
            action='PDF_GENERATED',
            description=f'PDF generated and downloaded'
        )
        
        return response
        
    except Quotation.DoesNotExist:
        raise Http404("Quotation not found")
    except Exception as e:
        return HttpResponse(f"Error generating PDF: {str(e)}", status=500)
