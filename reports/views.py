from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.views.generic import View

from sale.models import Check, CheckItem, ReturnedItem

class ReportsPage(LoginRequiredMixin, UserPassesTestMixin,View):
    template_name = "reports.html"
    
    
    def get(self, request):
        
        
        # Finding top cashier
        top_user_sale_count = 0
        top_cashier = None
        for user in User.objects.all():
            user_sales_count = user.checks.filter(status=True).count()
            if top_user_sale_count < user_sales_count:
                top_user_sale_count = user_sales_count
                top_cashier = user
          
        # Cashiers performances
        performances = []
        for user in User.objects.all():
            user_data = {
                "user" : user,
                "user_transaction_count": Check.user_performace(user.id)[0],
                "user_sales_revenue": Check.user_performace(user_id=user.id)[1],
                "user_average_sale": Check.user_performace(user_id=user.id)[2],
                "user_returns":user.returned_checks.all(),
                "user_portion":(Check.user_performace(user_id=user.id)[1] / Check.revenue()) * 100
            }
            performances.append(user_data)
        
        
        context = {
            "revenue": Check.revenue(),
            "transactions": Check.total_transactions(),
            "average_sale": Check.revenue() / Check.total_transactions(),
            "returns": ReturnedItem.total_items_returned(),
            "top_cashier": top_cashier,
            "performances": performances
        }
        return render(request, self.template_name, context)
    
    def test_func(self):
        return self.request.user.is_superuser
    
    def handle_no_permission(self):
        return redirect("/auth/login")