from django.shortcuts import render
from django.contrib.auth.decorators import login_required

# Create your views here.

def index(request):
    return render(request,'index.html')

def about(request):
    return render(request,'about.html')



# from django.shortcuts import render, redirect
# from .models import Contact

# def contact_view(request):
#     if request.method == 'POST':
#         name = request.POST.get('name')
#         email = request.POST.get('email')
#         subject = request.POST.get('subject')
#         message = request.POST.get('message')

#         # Save contact message to database
#         contact = Contact(name=name, email=email, subject=subject, message=message)
#         contact.save()

#         # Optionally, show a success message
#         return render(request, 'contact.html', {'msg': 'Your message has been sent successfully!'})

#     # GET request
#     return render(request, 'contact.html',{'error': 'Your message is not  sent successfully!'})



from django.shortcuts import render, redirect
from .models import Contact

def contact_view(request):
    if request.method == 'POST':
        if 'user_id' not in request.session:  # only logged-in users can send feedback
            return redirect('login')

        name = request.session.get('user_name')
        email = request.POST.get('email') 
        subject = request.POST.get('subject')
        message = request.POST.get('message')

        Contact.objects.create(name=name, email=email, subject=subject, message=message)
        return render(request, 'contact.html', {'msg': 'Your message has been sent successfully!'})

    return render(request, 'contact.html')





# # @login_required(login_url='login')
# def grievance(request):
#     return render(request,'grievance.html')

def status(request):
    # Check if user is logged in via session
    if 'user_id' not in request.session:
        return redirect('login')  # redirect to login page if not logged in

    return render(request, 'status.html')



from django.shortcuts import render, redirect
from .models import Complaint
import uuid

# def grievance(request):
#     if request.method == 'POST':
#         name = request.POST.get('name')
#         rollno = request.POST.get('roll')
#         email = request.POST.get('email')
#         category = request.POST.get('category')
#         details = request.POST.get('details')
#         file = request.FILES.get('file')

#         # Save complaint
#         complaint = Complaint(
#             name=name,
#             rollno=rollno,
#             email=email,
#             category=category,
#             details=details,
#             file=file
#         )
#         complaint.save()

#         return render(request, 'grievance.html', {
#             'msg': f'Complaint filed successfully. Reference ID: {complaint.reference}'
#         })

#     return render(request, 'grievance.html')


from django.shortcuts import render, redirect
from .models import Complaint
from account.models import Account

def grievance(request):
    if 'user_id' not in request.session:
        return redirect('login')

    if request.method == 'POST':
        student = Account.objects.get(id=request.session['user_id'])
        category = request.POST.get('category')
        details = request.POST.get('details')
        document = request.FILES.get('document')
        
        # Check for duplicate complaints
        if Complaint.objects.filter(student=student, category=category, details=details).exists():
            return render(request, "grievance.html", {"msg": "You have already submitted this complaint!"})

        # Create a new complaint
        Complaint.objects.create(
            student=student,
            category=category,
            details=details,
            document=document
        )
        return render(request, "grievance.html", {"msg": "Complaint submitted successfully!"})

    # Render empty form on GET
    return render(request, "grievance.html")


from django.shortcuts import render
from .models import Complaint
from account.models import Account

def check_status(request):
    context = {}

    if request.method == "POST":
        query = request.POST.get('complaintId', '').strip()

        try:
            if query.isdigit():
                # Search by Complaint ID
                try:
                    complaint = Complaint.objects.get(id=int(query))
                    context['complaints'] = [complaint]
                except Complaint.DoesNotExist:
                    context['error'] = "No complaint found with this Complaint ID."
            else:
                # Search by student's Roll Number
                student = Account.objects.filter(rollno__iexact=query).first()
                if student:
                    complaints = Complaint.objects.filter(student=student).order_by('-id')
                    complaints_list = list(complaints)
                    if complaints_list:
                        context['complaints'] = complaints_list
                    else:
                        context['error'] = "No complaints found for this Roll Number."
                else:
                    context['error'] = "No student found with this Roll Number."

        except Exception as e:
            context['error'] = f"An error occurred: {str(e)}"

    return render(request, 'status.html', context)
