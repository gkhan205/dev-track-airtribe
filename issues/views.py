import json
import os
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from issues.models import Reporter, Issue, CriticalIssue, LowPriorityIssue

# Path to the JSON files where we store data
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPORTERS_FILE = os.path.join(BASE_DIR, 'reporters.json')
ISSUES_FILE = os.path.join(BASE_DIR, 'issues.json')


def read_json_file(filepath):
    with open(filepath, 'r') as f:
        return json.load(f)


def write_json_file(filepath, data):
    with open(filepath, 'w') as f:
        json.dump(data, f, indent=2)


@csrf_exempt
def reporters_view(request):
    if request.method == 'POST':
        data = json.loads(request.body)

        reporter = Reporter(
            id=data['id'],
            name=data['name'],
            email=data['email'],
            team=data['team']
        )

        try:
            reporter.validate()
        except ValueError as e:
            return JsonResponse({'error': str(e)}, status=400)

        reporters = read_json_file(REPORTERS_FILE)
        reporters.append(reporter.to_dict())
        write_json_file(REPORTERS_FILE, reporters)

        return JsonResponse(reporter.to_dict(), status=201)

    elif request.method == 'GET':
        reporters = read_json_file(REPORTERS_FILE)

        reporter_id = request.GET.get('id')
        if reporter_id is not None:
            for reporter in reporters:
                if reporter['id'] == int(reporter_id):
                    return JsonResponse(reporter, status=200)
            return JsonResponse({'error': 'Reporter not found'}, status=404)

        return JsonResponse(reporters, safe=False, status=200)


@csrf_exempt
def issues_view(request):
    if request.method == 'POST':
        data = json.loads(request.body)

        if data['priority'] == 'critical':
            issue = CriticalIssue(
                id=data['id'],
                title=data['title'],
                description=data['description'],
                status=data['status'],
                priority=data['priority'],
                reporter_id=data['reporter_id']
            )
        elif data['priority'] == 'low':
            issue = LowPriorityIssue(
                id=data['id'],
                title=data['title'],
                description=data['description'],
                status=data['status'],
                priority=data['priority'],
                reporter_id=data['reporter_id']
            )
        else:
            issue = Issue(
                id=data['id'],
                title=data['title'],
                description=data['description'],
                status=data['status'],
                priority=data['priority'],
                reporter_id=data['reporter_id']
            )

        try:
            issue.validate()
        except ValueError as e:
            return JsonResponse({'error': str(e)}, status=400)

        response_data = issue.to_dict()
        response_data['message'] = issue.describe()

        issues = read_json_file(ISSUES_FILE)
        issues.append(issue.to_dict())
        write_json_file(ISSUES_FILE, issues)

        return JsonResponse(response_data, status=201)

    elif request.method == 'GET':
        issues = read_json_file(ISSUES_FILE)

        issue_id = request.GET.get('id')
        if issue_id is not None:
            for issue in issues:
                if issue['id'] == int(issue_id):
                    return JsonResponse(issue, status=200)
            return JsonResponse({'error': 'Issue not found'}, status=404)

        status_filter = request.GET.get('status')
        if status_filter is not None:
            filtered = [issue for issue in issues if issue['status'] == status_filter]
            return JsonResponse(filtered, safe=False, status=200)

        return JsonResponse(issues, safe=False, status=200)
