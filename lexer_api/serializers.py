from rest_framework import serializers

class LexerRequestSerializer(serializers.Serializer):
    language = serializers.ChoiceField(
        choices=[("c", "C"), ("cpp", "C++"), ("python", "Python")],
        default="cpp",
    )
    code = serializers.CharField(
        allow_blank=False,
        trim_whitespace=False,
        style={"base_template": "textarea.html", "rows": 10},
    )