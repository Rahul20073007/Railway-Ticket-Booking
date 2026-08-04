from django.db import models

# 1. User Registration Model
class register(models.Model):
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    user_name = models.CharField(max_length=100, unique=True)  # Added unique constraint
    email = models.EmailField(unique=True)                    # Added unique constraint
    password = models.CharField(max_length=100)

    def __str__(self):
        return self.user_name


# 2. Train Information Model
class Train(models.Model):
    train_number = models.CharField(max_length=20)
    train_name = models.CharField(max_length=100)
    source = models.CharField(max_length=100)
    destination = models.CharField(max_length=100)
    ticket_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    fare = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)

    def __str__(self):
        return f"{self.train_number} - {self.train_name}"


# 3. Booking Transaction Table
class Booking(models.Model):
    user = models.ForeignKey(register, on_delete=models.CASCADE)
    train = models.ForeignKey(Train, on_delete=models.CASCADE)
    pnr = models.CharField(max_length=10, unique=True)        # Added unique constraint
    passenger_count = models.IntegerField()
    total_fare = models.DecimalField(max_digits=10, decimal_places=2)
    booking_date = models.DateTimeField(auto_now_add=True)
    passenger_details = models.TextField()  # Stores structured JSON passenger records

    def __str__(self):
        return f"{self.pnr} - {self.user.user_name}"