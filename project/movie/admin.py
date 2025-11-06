from django.contrib import admin
from .models import Comment,Like,Dislike,Movie


admin.site.register(Movie)
admin.site.register(Comment)
admin.site.register(Like)
admin.site.register(Dislike)
