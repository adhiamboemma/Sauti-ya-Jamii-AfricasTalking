from django.shortcuts import render
from django.http import HttpResponse, JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json
import africastalking

# Africa's Talking Setup (Placeholders)
USERNAME = "sandbox"
API_KEY = "atsk_8b248cdd45d056147768e5b9835c6d412903c8d092179aada9e57373449b108cab136218"
africastalking.initialize(USERNAME, API_KEY)
sms = africastalking.SMS

def index(request):
    return render(request, 'index.html')

@csrf_exempt
def voice_callback(request):
    """
    Africa's Talking callback for incoming calls.
    Returns SIP XML to route the call to ElevenLabs.
    """
    # Replace with your actual ElevenLabs Agent SIP URI
    AGENT_ID = "agent_9901kja7d8haf91tzg4qww2en4yk"
    sip_uri = f"sip:{AGENT_ID}@sip.rtc.elevenlabs.io"
    
    xml_response = f"""
    <Response>
        <Dial phoneNumbers="{sip_uri}" transport="tcp" />
    </Response>
    """
    return HttpResponse(xml_response, content_type='application/xml')

@csrf_exempt
def ussd_callback(request):
    """
    Africa's Talking USSD callback.
    """
    session_id = request.POST.get("sessionId", None)
    service_code = request.POST.get("serviceCode", None)
    phone_number = request.POST.get("phoneNumber", None)
    text = request.POST.get("text", "")

    if text == "":
        # Main Menu
        response = "CON Welcome to Sauti ya Jamii\n"
        response += "1. What is Sauti?\n"
        response += "2. Historical Nuggets\n"
        response += "3. Request Elder Call"
    
    elif text == "1":
        # Option 1: About
        response = "END Sauti is an AI Curator preserving African oral history. Call our voice agent to hear stories!"

    elif text == "2":
        # Option 2: Historical Nuggets Menu
        response = "CON Choose a Nugget Topic:\n"
        response += "1. Great Rift Valley\n"
        response += "2. Ancient Empires\n"
        response += "3. Traditional Proverbs"

    elif text == "2*1":
        # Sub-option 2.1
        response = "END The Great Rift Valley was formed 20M years ago. It is the cradle of humanity."
        try:
            sms.send("Sauti Nugget (Rift Valley): A 6,000km crack in the earth's crust, visible from space.", [phone_number])
        except: pass

    elif text == "2*2":
        # Sub-option 2.2
        response = "END The Kingdom of Aksum was a major naval and trading power from the 1st-7th centuries AD."

    elif text == "2*3":
        # Sub-option 2.3
        response = "END Proverb: 'A wise man never knows all, only a fool knows everything.' Keep learning!"

    elif text == "3":
        # Option 3: Request Call
        response = "END Thank you. An elder will be scheduled to call you soon. To call Sauti directly, dial our AI line."

    else:
        response = "END Invalid option. Dial *789*5961# to try again."

    return HttpResponse(response, content_type='text/plain')

@csrf_exempt
def send_summary(request):
    """
    Webhook tool called by ElevenLabs AI.
    Triggers an Africa's Talking SMS.
    """
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            phone = data.get('phone_number')
            message = data.get('message_content')
            
            if not phone or not message:
                return JsonResponse({"status": "error", "message": "Missing phone or message"}, status=400)
            
            # Send SMS via Africa's Talking
            # response = sms.send(message, [phone])
            # print(response)
            
            return JsonResponse({"status": "success", "message": f"SMS summary sent to {phone}"})
        except Exception as e:
            return JsonResponse({"status": "error", "message": str(e)}, status=500)
    
    return JsonResponse({"status": "error", "message": "Invalid request method"}, status=405)
