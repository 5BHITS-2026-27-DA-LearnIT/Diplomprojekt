"""Gemeinsame Bausteine für die API-Views."""


class OwnedByUserMixin:
    """Schränkt eine View auf die Daten des angemeldeten Benutzers ein.

    Schüler dürfen nur ihre eigenen Lernergebnisse, Testversuche und
    Wiederholungsstatus lesen und anlegen (Issue #12). Jede View, die
    benutzerbezogene Daten liefert, erbt von diesem Mixin:

        class ReviewStateViewSet(OwnedByUserMixin, viewsets.ModelViewSet):
            queryset = ReviewState.objects.all()

    ``owner_field`` ist der Name des Fremdschlüssels auf den Benutzer.
    """

    owner_field = 'user'

    def get_queryset(self):
        return super().get_queryset().filter(**{self.owner_field: self.request.user})

    def perform_create(self, serializer):
        # Der Besitzer kommt immer aus der Sitzung, nie aus den Anfragedaten.
        serializer.save(**{self.owner_field: self.request.user})
