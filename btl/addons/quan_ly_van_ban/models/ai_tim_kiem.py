import requests
import json
from odoo import models, fields

class AITimKiem(models.Model):
    _name = 'ai_tim_kiem'
    _description = 'AI Chatbot Gemini 3'

    cau_hoi = fields.Text(string="Câu hỏi")
    ket_qua = fields.Html(string="Kết quả", readonly=True)

    def action_hoi_ai(self):
        self.ensure_one()
        
    
        API_KEY = "AIzaSyDNfkIIOiOO5vIvGd0jjhpeZhAyk_ZOyXs" 

       
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-3-flash-preview:generateContent?key={API_KEY}"
        
        van_bans = self.env['danh_sach_van_ban'].search([])
        context = "\n".join([f"- Mã: {vb.ma}, Tên: {vb.ten}" for vb in van_bans])

        prompt = f"Dựa vào danh sách:\n{context}\n\nTìm mã văn bản cho: {self.cau_hoi}. Chỉ trả lời dạng: Mã: <ma>"

        payload = {
            "contents": [{"parts": [{"text": prompt}]}]
        }
        headers = {'Content-Type': 'application/json'}

        try:
            response = requests.post(url, headers=headers, json=payload, timeout=30)
            result = response.json()

            if response.status_code != 200:
                self.ket_qua = f"<b style='color:red'>Lỗi API ({response.status_code}):</b> {result.get('error', {}).get('message')}"
                return

            ai_text = result['candidates'][0]['content']['parts'][0]['text']
            ma_vb = ai_text.replace("Mã:", "").replace("Mã", "").replace(":", "").strip()

            van_ban = self.env['danh_sach_van_ban'].search([('ma', '=', ma_vb)], limit=1)
            
            if van_ban:
                base_url = self.env['ir.config_parameter'].sudo().get_param('web.base.url')
                link = f"{base_url}/web#id={van_ban.id}&model=danh_sach_van_ban&view_type=form"
                self.ket_qua = f'''
                    <div style="background:#f0fdf4; border:2px solid #22c55e; padding:15px; border-radius:10px;">
                        <h4 style="color:#166534; margin:0;">🚀 Gemini 3 đã tìm thấy!</h4>
                        <p><b>Mã:</b> {van_ban.ma} | <b>Tên:</b> {van_ban.ten}</p>
                        <a href="{link}" target="_blank" style="display:inline-block; padding:10px 20px; background:#22c55e; color:white; border-radius:5px; text-decoration:none; font-weight:bold;">👉 MỞ VĂN BẢN NGAY</a>
                    </div>
                '''
            else:
                self.ket_qua = f"AI trả về mã {ma_vb} nhưng database chưa có."

        except Exception as e:
            self.ket_qua = f"Lỗi hệ thống: {str(e)}"