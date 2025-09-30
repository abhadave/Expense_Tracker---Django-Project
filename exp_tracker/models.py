from django.db import models
from datetime import datetime
# Create your models here.

class Account(models.Model):
    name = models.CharField(max_length=100)
    expense = models.FloatField(default=0)
    user = models.ForeignKey('auth.User',on_delete=models.CASCADE)
    expense_list = models.ManyToManyField('Expense',blank=True)

class Expense(models.Model):
    name = models.CharField(max_length=100)
    amount = models.FloatField(default=0)
    date = models.DateField(null=False,default=datetime.now().date())
    long_term = models.BooleanField(default=False)
    interest_rate = models.FloatField(default=0,null=True,blank=True)
    end_date = models.DateField(null=True, blank=True)
    monthly_expenses = models.FloatField(default=0,null=True,blank=True)
    user = models.ForeignKey('auth.User',on_delete=models.CASCADE)


    def save(self, *args , **kwargs):
        if self.long_term:
            self.monthly_expenses = self.calculate_monthly_expense()
        super(Expense, self).save(*args, **kwargs)



    def calculate_monthly_expense(self): 
        if self.long_term: 
            if self.interest_rate == 0: 
                months = (self.end_date - self.date).days // 30 
                return self.amount / months if months > 0 else self.amount 
            else: 
                months = (self.end_date.year - self.date.year) * 12 + (self.end_date.month - self.date.month) 
                monthly_rate = self.interest_rate / 12 / 100 
                if months > 0: 
                    return (self.amount * monthly_rate) / (1 - (1 + monthly_rate) ** -months) 
                else: return self.amount 
                
        else: return self.monthly_expenses
    