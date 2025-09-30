from django.shortcuts import render,redirect
from django.http import HttpResponse
from django.contrib.auth.models import User
from django.contrib.auth import authenticate,login,logout
from django.contrib.auth.forms import AuthenticationForm
from .forms import ExpenseForm
from exp_tracker import models
from .models import Account, Expense
from django.views.generic import TemplateView
from django.views.generic.edit import FormView
from django.views.generic import ListView
from datetime import datetime
from django.utils.safestring import mark_safe
from dateutil.relativedelta import relativedelta
from django.db.models import Sum, Count, F
import plotly.express as px
from plotly.graph_objs import *


# Create your views here.

def home(request):
    return render(request,'home/home.html')

def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('home')
    else:
        form = AuthenticationForm()
    return render(request, 'registration/login.html', {'form': form})


class ExpenseListView(FormView):
    template_name = 'expenses/expenses_list.html'
    form_class = ExpenseForm
    success_url = '/'  # Update this with the correct URL

    def form_valid(self, form):
        account, _ = Account.objects.get_or_create(user=self.request.user)


        expense = Expense(
            name=form.cleaned_data['name'],
            amount=form.cleaned_data['amount'],
            interest_rate=form.cleaned_data['interest_rate'],
            date=form.cleaned_data['date'],
            end_date=form.cleaned_data['end_date'],
            long_term=form.cleaned_data['long_term'],
            user=self.request.user
        )
        expense.save()
        account.expense_list.add(expense)
        return super().form_valid(form)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        accounts = Account.objects.filter(user=user)
        expense_data_graph = {}
        expense_data = {}


#Loops across all months until end_date
        for account in accounts:  # Loop over all accounts
            expenses = account.expense_list.all() # Get all expenses for this account
            for expense in expenses:
                if expense.long_term and expense.monthly_expenses:
                   # Case 1: Long-term expense with monthly installments
                   current_date = expense.date
                   while current_date <= expense.end_date:
                    year_month = current_date.strftime('%Y-%m')   # e.g. '2025-09'
                    if year_month not in expense_data_graph:
                        expense_data_graph[year_month] = []

                    expense_data_graph[year_month].append({
                        'name': expense.name,
                        'amount': expense.monthly_expenses,  # spread over months
                        'date': current_date,
                        'end_date': expense.end_date,
                    
                    })
                         # Move to next month
                    current_date = current_date + relativedelta(months=1)
                else:
                    # Case 2: Normal one-time expense
                    year_month = expense.date.strftime('%Y-%m')
                    if year_month not in expense_data_graph:
                        expense_data_graph[year_month] = []

                    expense_data_graph[year_month].append({
                        'name': expense.name,
                        'amount': expense.amount,
                        'date': expense.date,
                    })    

# Only adds 1 month (start)                
        for account in accounts:  # Loop over all accounts
            expenses = account.expense_list.all() # Get all expenses for this account
            for expense in expenses:
                if expense.long_term and expense.monthly_expenses:
                    current_date = expense.date
                    year_month = current_date.strftime('%Y-%m')   # e.g. '2025-09'
                    if year_month not in expense_data:
                        expense_data[year_month] = []

                    expense_data[year_month].append({
                        'name': expense.name,
                        'amount': expense.monthly_expenses,  # spread over months
                        'date': current_date,
                        'end_date': expense.end_date,
                        'long_term': expense.long_term,
                    })
                                # Move to next month
                    current_date = current_date + relativedelta(months=1)
                else:
                    # Case 2: Normal one-time expense
                    year_month = expense.date.strftime('%Y-%m')
                    if year_month not in expense_data:
                         expense_data[year_month] = []

                    expense_data[year_month].append({
                        'name': expense.name,
                        'amount': expense.amount,
                        'date': expense.date,
                    })

        # Convert the expense_data_graph into aggregated_data
        aggregated_data = [{'year_month': key, 'expenses': sum(item['amount'] for item in value)} for key, value in expense_data_graph.items()]


        context['expense_data'] = expense_data
        context['aggregated_data'] = aggregated_data

        # Prepare graph_data for generating the Plotly graph
        graph_data = {
            'months': [item['year_month'] for item in aggregated_data],
            'expenses': [item['expenses'] for item in aggregated_data]
        }
        graph_data['chart'] = generate_graph(graph_data)
        context['graph_data'] = mark_safe(graph_data['chart'])  # Use mark_safe to render the JSON as HTML

        return context
    
def generate_graph(data):
    
    fig = px.bar(data, x='months', y='expenses', title='Monthly Expenses')
    fig.update_layout(
        xaxis=dict(rangeslider=dict(visible=True)),
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font_color='rgba(0,0,0,1)',
    )
    fig.update_traces(marker_color='#008c41')

    graph_json = fig.to_json()

    return graph_json



def custom_logout(request):
    logout(request)
    return redirect('login')