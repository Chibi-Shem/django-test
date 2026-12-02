from django.views.generic import TemplateView
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import ensure_csrf_cookie
from rest_framework import status
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.response import Response
from rest_framework.views import APIView

from routing.serializers import RouteRequestSerializer
from routing.services.csv_stations import CsvStationsError
from routing.services.geocoding import GeocodeError
from routing.services.import_stations import import_stations_csv
from routing.services.osrm import OsrmError
from routing.services.route_planner import RoutePlanningError, plan_trip


class DemoPageView(TemplateView):
    template_name = "routing/demo.html"


@method_decorator(ensure_csrf_cookie, name="dispatch")
class CsrfCookieView(APIView):
    def get(self, request):
        return Response({"detail": "ok"})


class FuelStationImportView(APIView):
    parser_classes = [MultiPartParser, FormParser]

    def post(self, request):
        upload = request.FILES.get("file")
        if not upload:
            return Response({"detail": "file is required"}, status=400)
        try:
            text = upload.read().decode("utf-8-sig")
            summary = import_stations_csv(text)
        except CsvStationsError as exc:
            return Response({"detail": str(exc)}, status=400)
        except Exception as exc:
            return Response({"detail": str(exc)}, status=502)
        return Response(summary, status=status.HTTP_200_OK)


class RoutePlanView(APIView):
    parser_classes = [JSONParser]

    def post(self, request):
        serializer = RouteRequestSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=400)

        data = serializer.validated_data
        try:
            result = plan_trip(
                start=data["start"],
                finish=data["finish"],
                starting_miles_to_travel=data["starting_miles_to_travel"],
            )
        except RoutePlanningError as exc:
            return Response({"detail": str(exc)}, status=exc.status_code)
        except GeocodeError as exc:
            status_code = 404 if "not found" in str(exc).lower() else 502
            return Response({"detail": str(exc)}, status=status_code)
        except OsrmError as exc:
            return Response({"detail": str(exc)}, status=502)
        except ValueError as exc:
            if "unreachable" in str(exc).lower():
                return Response({"detail": str(exc)}, status=400)
            return Response({"detail": str(exc)}, status=400)

        return Response(result, status=200)
