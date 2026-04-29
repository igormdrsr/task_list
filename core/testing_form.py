from django import forms

class ExampleForm(forms.Form):
    your_name = forms.CharField(
        label="Your name", 
        max_length=100, 
        error_messages={"max_length": "O nome pode ter no máximo 100 caracteres!"})
    email = forms.EmailField()
    sender = forms.CharField(widget=forms.Textarea)
    cc_myself = forms.BooleanField(required=False)


# f = ContactForm()
# print(f.is_bound)