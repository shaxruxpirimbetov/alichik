from django.db import IntegrityError, transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import permissions
from rest_framework.response import Response
from rest_framework.views import APIView

from . import services
from .models import ChessMatch


def my_matches(user):
    return ChessMatch.objects.filter(Q(challenger=user) | Q(owner=user))


def reply(match, user):
    # отметка «заявитель всё ещё на сайте»
    if match.challenger_id == user.pk and match.status in ChessMatch.OPEN:
        match.last_seen = timezone.now()
        ChessMatch.objects.filter(pk=match.pk).update(last_seen=match.last_seen)
    return Response(services.state(match, user))


class ChessAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get_match(self, pk):
        # чужие партии не видны: вернётся 404
        return get_object_or_404(my_matches(self.request.user), pk=pk)


class CurrentAPIView(ChessAPIView):
    def get(self, request):
        match = (my_matches(request.user).filter(status__in=ChessMatch.OPEN)
                 .select_related("challenger").first())
        if not match:
            return Response({"id": None})
        return reply(match, request.user)


class RequestAPIView(ChessAPIView):
    def post(self, request):
        if request.user.is_superuser:
            return Response({"detail": "Это ваш сайт: заявки принимаются в админке."}, status=400)
        match = ChessMatch.objects.filter(challenger=request.user,
                                          status__in=ChessMatch.OPEN).first()
        if not match:
            try:
                with transaction.atomic():
                    match = ChessMatch.objects.create(challenger=request.user)
            except IntegrityError:
                match = ChessMatch.objects.get(challenger=request.user,
                                               status__in=ChessMatch.OPEN)
        return reply(match, request.user)


class DetailAPIView(ChessAPIView):
    def get(self, request, pk):
        return reply(self.get_match(pk), request.user)


class CancelAPIView(ChessAPIView):
    def post(self, request, pk):
        self.get_match(pk)
        ChessMatch.objects.filter(pk=pk, challenger=request.user,
                                  status=ChessMatch.Status.PENDING
                                  ).update(status=ChessMatch.Status.CANCELLED)
        return reply(self.get_match(pk), request.user)


class MoveAPIView(ChessAPIView):
    def post(self, request, pk):
        self.get_match(pk)
        try:
            match = services.make_move(pk, request.user, str(request.data.get("move", "")))
        except services.ChessError as error:
            return Response({"detail": str(error)}, status=400)
        return reply(match, request.user)


class ResignAPIView(ChessAPIView):
    def post(self, request, pk):
        self.get_match(pk)
        try:
            match = services.resign(pk, request.user)
        except services.ChessError as error:
            return Response({"detail": str(error)}, status=400)
        return reply(match, request.user)
