import { useCallback, useEffect, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import Badge from "../../../components/common/Badge";
import Button from "../../../components/common/Button";
import EmptyState from "../../../components/common/EmptyState";
import ErrorAlert from "../../../components/common/ErrorAlert";
import Pagination from "../../../components/common/Pagination";
import Spinner from "../../../components/common/Spinner";
import { useToast } from "../../../context/ToastContext";
import { formatDate } from "../../../utils/date";
import { projectService } from "../../projects/services/projectService";
import TaskFormModal from "../components/TaskFormModal";
import TaskKanbanBoard from "../components/TaskKanbanBoard";
import { taskService } from "../services/taskService";

const STATUS_TONES = {
  Todo: "slate",
  "In Progress": "amber",
  Completed: "emerald",
};

const PRIORITY_TONES = {
  Low: "slate",
  Medium: "indigo",
  High: "red",
};

export default function TasksPage() {
  const [searchParams, setSearchParams] = useSearchParams();
  const { showToast } = useToast();

  const initialProjectId = searchParams.get("project_id") || "";
  const initialCreate = searchParams.get("create") === "1";

  const [projects, setProjects] = useState([]);
  const [tasksData, setTasksData] = useState({
    items: [],
    page: 1,
    limit: 12,
    total: 0,
    total_pages: 0,
  });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [viewMode, setViewMode] = useState("kanban");
  const [createOpen, setCreateOpen] = useState(initialCreate);

  const [searchInput, setSearchInput] = useState("");
  const [debouncedSearch, setDebouncedSearch] = useState("");
  const [projectId, setProjectId] = useState(initialProjectId);
  const [statusFilter, setStatusFilter] = useState("");
  const [priorityFilter, setPriorityFilter] = useState("");
  const [assignedToMe, setAssignedToMe] = useState(false);
  const [sortBy, setSortBy] = useState("created_at");
  const [sortOrder, setSortOrder] = useState("desc");
  const [page, setPage] = useState(1);

  useEffect(() => {
    const timer = window.setTimeout(() => {
      setDebouncedSearch(searchInput.trim());
      setPage(1);
    }, 300);
    return () => window.clearTimeout(timer);
  }, [searchInput]);

  useEffect(() => {
    projectService
      .listProjects()
      .then(setProjects)
      .catch(() => setProjects([]));
  }, []);

  const loadTasks = useCallback(async () => {
    setLoading(true);
    setError("");
    try {
      const params = {
        page,
        limit: 12,
        sort_by: sortBy,
        sort_order: sortOrder,
      };
      if (debouncedSearch) params.search = debouncedSearch;
      if (projectId) params.project_id = projectId;
      if (statusFilter) params.status = statusFilter;
      if (priorityFilter) params.priority = priorityFilter;
      if (assignedToMe) params.assigned_to_me = true;

      const data = await taskService.searchTasks(params);
      setTasksData(data);
    } catch (err) {
      setError(err.message || "Failed to load tasks");
    } finally {
      setLoading(false);
    }
  }, [
    page,
    sortBy,
    sortOrder,
    debouncedSearch,
    projectId,
    statusFilter,
    priorityFilter,
    assignedToMe,
  ]);

  useEffect(() => {
    loadTasks();
  }, [loadTasks]);

  const handleStatusChange = async (task, nextStatus) => {
    setError("");
    try {
      await taskService.patchTask(task.id, { status: nextStatus });
      showToast(`Task moved to ${nextStatus}`, "success");
      await loadTasks();
    } catch (err) {
      setError(err.message || "Unable to update task status");
    }
  };

  const handleResetFilters = () => {
    setSearchInput("");
    setDebouncedSearch("");
    setProjectId("");
    setStatusFilter("");
    setPriorityFilter("");
    setAssignedToMe(false);
    setSortBy("created_at");
    setSortOrder("desc");
    setPage(1);
    setSearchParams({});
  };

  const hasActiveFilters = Boolean(
    debouncedSearch || projectId || statusFilter || priorityFilter || assignedToMe
  );

  return (
    <div className="space-y-6">
      <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Tasks</h1>
          <p className="mt-1 text-sm text-slate-500">
            Search, filter, and track tasks across your accessible projects.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <div className="inline-flex rounded-lg border border-slate-300 bg-white p-0.5">
            <button
              type="button"
              onClick={() => setViewMode("kanban")}
              className={`rounded-md px-3 py-1.5 text-xs font-medium transition ${
                viewMode === "kanban"
                  ? "bg-indigo-600 text-white"
                  : "text-slate-600 hover:text-slate-900"
              }`}
            >
              Kanban
            </button>
            <button
              type="button"
              onClick={() => setViewMode("list")}
              className={`rounded-md px-3 py-1.5 text-xs font-medium transition ${
                viewMode === "list"
                  ? "bg-indigo-600 text-white"
                  : "text-slate-600 hover:text-slate-900"
              }`}
            >
              List
            </button>
          </div>
          <Button onClick={() => setCreateOpen(true)}>+ Create Task</Button>
        </div>
      </div>

      <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
        <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-6">
          <input
            type="search"
            aria-label="Search tasks"
            placeholder="Search title or description..."
            value={searchInput}
            onChange={(e) => setSearchInput(e.target.value)}
            className="rounded-lg border border-slate-300 px-3 py-2 text-sm focus:border-indigo-500 focus:outline-none focus:ring-2 focus:ring-indigo-200 lg:col-span-2"
          />

          <select
            aria-label="Filter by project"
            value={projectId}
            onChange={(e) => {
              setProjectId(e.target.value);
              setPage(1);
            }}
            className="rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm focus:border-indigo-500 focus:outline-none"
          >
            <option value="">All Projects</option>
            {projects.map((p) => (
              <option key={p.id} value={p.id}>
                {p.name}
              </option>
            ))}
          </select>

          <select
            aria-label="Filter by status"
            value={statusFilter}
            onChange={(e) => {
              setStatusFilter(e.target.value);
              setPage(1);
            }}
            className="rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm focus:border-indigo-500 focus:outline-none"
          >
            <option value="">All Statuses</option>
            <option value="Todo">Todo</option>
            <option value="In Progress">In Progress</option>
            <option value="Completed">Completed</option>
          </select>

          <select
            aria-label="Filter by priority"
            value={priorityFilter}
            onChange={(e) => {
              setPriorityFilter(e.target.value);
              setPage(1);
            }}
            className="rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm focus:border-indigo-500 focus:outline-none"
          >
            <option value="">All Priorities</option>
            <option value="High">High</option>
            <option value="Medium">Medium</option>
            <option value="Low">Low</option>
          </select>

          <select
            aria-label="Sort tasks"
            value={`${sortBy}:${sortOrder}`}
            onChange={(e) => {
              const [field, dir] = e.target.value.split(":");
              setSortBy(field);
              setSortOrder(dir);
              setPage(1);
            }}
            className="rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm focus:border-indigo-500 focus:outline-none"
          >
            <option value="created_at:desc">Newest First</option>
            <option value="due_date:asc">Due Date (Earliest)</option>
            <option value="priority:desc">Priority (High → Low)</option>
            <option value="priority:asc">Priority (Low → High)</option>
          </select>
        </div>

        <div className="mt-3 flex flex-wrap items-center justify-between gap-3 border-t border-slate-100 pt-3">
          <label className="inline-flex cursor-pointer items-center gap-2 text-sm text-slate-700">
            <input
              type="checkbox"
              checked={assignedToMe}
              onChange={(e) => {
                setAssignedToMe(e.target.checked);
                setPage(1);
              }}
              className="h-4 w-4 rounded border-slate-300 text-indigo-600 focus:ring-indigo-500"
            />
            Assigned to me only
          </label>

          {hasActiveFilters && (
            <button
              type="button"
              onClick={handleResetFilters}
              className="text-xs font-semibold text-indigo-600 hover:text-indigo-500"
            >
              Reset all filters
            </button>
          )}
        </div>
      </div>

      <ErrorAlert message={error} onDismiss={() => setError("")} />

      {loading ? (
        <Spinner label="Loading tasks..." />
      ) : tasksData.items.length === 0 ? (
        <EmptyState
          title={hasActiveFilters ? "No matching tasks found" : "No tasks yet"}
          description={
            hasActiveFilters
              ? "Try adjusting your search keywords or filter selections."
              : "Create a task in one of your projects to get started."
          }
          action={
            hasActiveFilters ? (
              <Button variant="secondary" onClick={handleResetFilters}>
                Clear Filters
              </Button>
            ) : (
              <Button onClick={() => setCreateOpen(true)}>Create Task</Button>
            )
          }
        />
      ) : (
        <div className="space-y-5">
          {viewMode === "kanban" ? (
            <TaskKanbanBoard
              tasks={tasksData.items}
              onStatusChange={handleStatusChange}
            />
          ) : (
            <div className="overflow-x-auto rounded-xl border border-slate-200 bg-white shadow-sm">
              <table className="min-w-full divide-y divide-slate-200 text-sm">
                <thead className="bg-slate-50 text-left text-xs font-semibold uppercase tracking-wider text-slate-500">
                  <tr>
                    <th className="px-4 py-3">Task</th>
                    <th className="px-4 py-3">Project</th>
                    <th className="px-4 py-3">Assignee</th>
                    <th className="px-4 py-3">Priority</th>
                    <th className="px-4 py-3">Status</th>
                    <th className="px-4 py-3">Due Date</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {tasksData.items.map((task) => (
                    <tr key={task.id} className="hover:bg-slate-50">
                      <td className="px-4 py-3 font-medium text-slate-900">
                        <Link
                          to={`/tasks/${task.id}`}
                          className="hover:text-indigo-600"
                        >
                          {task.title}
                        </Link>
                      </td>
                      <td className="px-4 py-3 text-slate-600">
                        {task.project_name}
                      </td>
                      <td className="px-4 py-3 text-slate-600">
                        {task.assignee?.name || "Unassigned"}
                      </td>
                      <td className="px-4 py-3">
                        <Badge tone={PRIORITY_TONES[task.priority]}>
                          {task.priority}
                        </Badge>
                      </td>
                      <td className="px-4 py-3">
                        <Badge tone={STATUS_TONES[task.status]}>
                          {task.status}
                        </Badge>
                      </td>
                      <td className="px-4 py-3 text-xs text-slate-500">
                        {formatDate(task.due_date)}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}

          <Pagination
            page={tasksData.page}
            totalPages={tasksData.total_pages}
            total={tasksData.total}
            onPageChange={setPage}
          />
        </div>
      )}

      <TaskFormModal
        isOpen={createOpen}
        onClose={() => setCreateOpen(false)}
        defaultProjectId={projectId}
        onCreated={async () => {
          showToast("Task created successfully", "success");
          await loadTasks();
        }}
      />
    </div>
  );
}
