from rest_framework.generics import GenericAPIView
from rest_framework.response import Response
from rest_framework import status
from .serializers import LexerRequestSerializer
from .engine import LexicalAnalyzer

class TokenizeView(GenericAPIView):
    serializer_class = LexerRequestSerializer

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        language = serializer.validated_data["language"]
        code = serializer.validated_data["code"]

        lexer = LexicalAnalyzer(language=language)
        tokens = lexer.tokenize(code)

        summary = {}
        for tok in tokens:
            summary[tok["type"]] = summary.get(tok["type"], 0) + 1

        return Response(
            {
                "language": language,
                "total_tokens": len(tokens),
                "summary": summary,
                "tokens": tokens,
            },
            status=status.HTTP_200_OK,
        )