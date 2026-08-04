import json
import secrets
import string
from django.shortcuts import render, redirect 
from django.contrib import messages
from .models import register, Train, Booking 


def generate_unique_pnr():
    """Generates a secure 10-digit unique PNR number."""
    while True:
        pnr = ''.join(secrets.choice(string.digits) for _ in range(10))
        if not Booking.objects.filter(pnr=pnr).exists():
            return pnr


# 1. Login Logic
def login(request):
    if request.method == "POST":
        u_name = request.POST.get('user_name', '').strip()
        p_word = request.POST.get('password', '').strip()
        
        user_data = register.objects.filter(user_name=u_name, password=p_word).first()
        
        if user_data:
            request.session['user_id'] = user_data.id
            request.session['first_name'] = user_data.first_name
            return redirect('home')  
        else:
            messages.error(request, "Invalid Username or Password!")
            return redirect('login')

    return render(request, 'login.html')


# 2 & 3. Registration Logic
def userregister(request):
    if request.method == "POST":
        u_name = request.POST.get('user_name', '').strip()
        email = request.POST.get('email', '').strip()

        if register.objects.filter(user_name=u_name).exists():
            messages.error(request, "Username already taken!")
            return render(request, 'register.html')

        add = register()
        add.first_name = request.POST.get('first_name', '').strip()
        add.last_name = request.POST.get('last_name', '').strip()
        add.user_name = u_name
        add.email = email
        add.password = request.POST.get('password')
        add.save()

        messages.success(request, "Registration successful! Please login.")
        return redirect('login')  

    return render(request, 'register.html')


# 4. Home & Search Dashboard
def home(request):
    if 'user_id' not in request.session:
        messages.warning(request, "Please login first!")
        return redirect('login')
        
    if request.method == "POST" and 'book_ticket' in request.POST:
        train_id = request.POST.get('train_id')
        try:
            passenger_count = int(request.POST.get('passenger_count', 1))
        except ValueError:
            passenger_count = 1

        payment_verified = request.POST.get('payment_verified') == 'true'
        
        selected_train = Train.objects.filter(id=train_id).first()
        current_user = register.objects.filter(id=request.session['user_id']).first()
        
        if not selected_train:
            messages.error(request, "Selected train does not exist.")
            return redirect('home')

        # Passenger details retrieval
        passengers_list = []
        if payment_verified:
            raw_data = request.POST.get('passengers_data')
            if raw_data:
                try:
                    passengers_list = json.loads(raw_data)
                except json.JSONDecodeError:
                    passengers_list = []
        else:
            for i in range(1, passenger_count + 1):
                name = request.POST.get(f'passenger_name_{i}')
                age = request.POST.get(f'passenger_age_{i}')
                gender = request.POST.get(f'passenger_gender_{i}')
                berth = request.POST.get(f'passenger_berth_{i}')
                if name:
                    passengers_list.append({
                        'index': i, 'name': name, 'age': age, 'gender': gender, 'berth': berth
                    })

        # Fare calculation
        base_fare = 400.0
        if hasattr(selected_train, 'fare') and selected_train.fare is not None:
            base_fare = float(selected_train.fare)
        elif hasattr(selected_train, 'ticket_price') and selected_train.ticket_price is not None:
            base_fare = float(selected_train.ticket_price)

        total_fare = base_fare * passenger_count

        # Stage 1: Render payment page
        if not payment_verified:
            return render(request, 'payment.html', {
                'total_fare': total_fare,
                'train_id': train_id,
                'passenger_count': passenger_count,
                'passengers_raw': json.dumps(passengers_list), 
                'passengers_list': passengers_list
            })

        # Stage 2: Save Booking Record
        pnr_number = generate_unique_pnr()
        
        Booking.objects.create(
            user=current_user,
            train=selected_train,
            pnr=pnr_number,
            passenger_count=passenger_count,
            total_fare=total_fare,
            passenger_details=json.dumps(passengers_list)
        )
        
        return render(request, 'successful.html', {
            'pnr': pnr_number,
            'count': passenger_count,
            'train': selected_train,
            'passengers': passengers_list,
            'total_fare': total_fare
        })

    # Train Search Logic
    from_station = request.GET.get('from_station', '').strip()
    to_station = request.GET.get('to_station', '').strip()
    trains = None
    searched = False

    if from_station and to_station:
        trains = Train.objects.filter(
            source__icontains=from_station, 
            destination__icontains=to_station
        )
        searched = True

    context = {
        'trains': trains, 
        'searched': searched, 
        'from_station': from_station, 
        'to_station': to_station
    }
    return render(request, 'home.html', context)


# 5. Bookings History Dashboard
def my_bookings(request):
    if 'user_id' not in request.session:
        messages.warning(request, "Please login first!")
        return redirect('login')
        
    current_user_id = request.session['user_id']
    user_history = Booking.objects.filter(user_id=current_user_id).order_by('-booking_date')
    
    formatted_bookings = []
    for booking in user_history:
        p_details = []
        if booking.passenger_details:
            try:
                p_details = json.loads(booking.passenger_details)
            except json.JSONDecodeError:
                p_details = []

        booking_dt = getattr(booking, 'booking_date', None)
        formatted_date = booking_dt.strftime("%d %b %Y - %I:%M %p") if booking_dt else "N/A"

        formatted_bookings.append({
            'pnr': booking.pnr,
            'train_number': booking.train.train_number if booking.train else "N/A",
            'train_name': booking.train.train_name if booking.train else "Unknown Train",
            'source': booking.train.source if booking.train else "N/A",
            'destination': booking.train.destination if booking.train else "N/A",
            'count': booking.passenger_count,
            'total_fare': booking.total_fare,
            'date': formatted_date,
            'passengers': p_details
        })
        
    return render(request, 'my_booking.html', {'bookings': formatted_bookings})


# 6. Logout View
def logout(request):
    request.session.flush() 
    return redirect('login')