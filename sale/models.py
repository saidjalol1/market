from django.db import models
from django.contrib.auth.models import User

from store.models import Products, Discount


class Check(models.Model):
    payment_type = models.CharField(max_length=10)
    sold = models.DateTimeField(blank=True, null=True)
    status = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="checks")
    

    def overall(self):
        sum_ = sum([i.total() for i in self.check_items.all()])
        return sum_
    
    def discount(self):
        sum_discount = sum([i.discount_sum() for i in self.check_items.all()])
        return sum_discount
    
    def to_pay(self):
        return self.overall() - self.discount()
    
    @classmethod
    def revenue(cls):
        return sum([i.to_pay() for i in cls.objects.all()])

    @classmethod
    def total_transactions(cls):
        return cls.objects.filter(status=True).count()

    @classmethod
    def user_performace(cls, user_id):
        transactions_count = cls.objects.filter(status=True, user_id=user_id).count()
        overall_sale_sum = sum([i.to_pay() for i in cls.objects.filter(status=True, user_id=user_id)])
        avarage_sale  = overall_sale_sum / transactions_count if overall_sale_sum > 0 and transactions_count > 0 else 0 
        return (transactions_count, overall_sale_sum, avarage_sale)
    
    
class CheckItem(models.Model):
    product = models.ForeignKey(Products, on_delete=models.CASCADE, related_name="items")
    amount = models.FloatField(default=1)

    checks = models.ForeignKey(Check, on_delete=models.CASCADE, related_name="check_items")
    
    def total(self):
        return self.product.sell_price * self.amount
    
    def discount_sum(self):
        try:
            active_discount = self.product.get_discount().latest("created_at").value
            return active_discount 
        except Discount.DoesNotExist as error:
            return 0
        
        

class ReturnedItem(models.Model):
    amount = models.FloatField(default=0)
    payment_type = models.CharField(max_length=10)
    cause = models.CharField(max_length=200)
    created_at = models.DateTimeField(auto_now_add=True)
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name = "returned_checks")
    checks = models.ForeignKey(Check, on_delete=models.CASCADE)
    paroduct = models.ForeignKey(Products, on_delete=models.CASCADE)    
    
    @classmethod
    def total_items_returned(cls):
        return cls.objects.count()
