import { useCallback, useEffect, useState } from "react";
import Badge from "../../../components/common/Badge";
import Button from "../../../components/common/Button";
import ConfirmDialog from "../../../components/common/ConfirmDialog";
import ErrorAlert from "../../../components/common/ErrorAlert";
import Spinner from "../../../components/common/Spinner";
import FormInput from "../../../components/forms/FormInput";
import { useToast } from "../../../context/ToastContext";
import { formatDate } from "../../../utils/date";
import { isValidEmail } from "../../../utils/validation";
import { authService } from "../../auth/services/authService";
import { memberService } from "../services/memberService";

export default function MemberManagementSection({
  projectId,
  isOwner,
  onMembersChanged,
}) {
  const { showToast } = useToast();
  const [members, setMembers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const [emailInput, setEmailInput] = useState("");
  const [suggestions, setSuggestions] = useState([]);
  const [adding, setAdding] = useState(false);
  const [memberToRemove, setMemberToRemove] = useState(null);
  const [removing, setRemoving] = useState(false);

  const loadMembers = useCallback(async () => {
    setLoading(true);
    setError("");
    try {
      const data = await memberService.listMembers(projectId);
      setMembers(data);
    } catch (err) {
      setError(err.message || "Failed to load project members");
    } finally {
      setLoading(false);
    }
  }, [projectId]);

  useEffect(() => {
    loadMembers();
  }, [loadMembers]);

  useEffect(() => {
    if (!isOwner) return;
    const query = emailInput.trim();
    if (query.length < 2) {
      setSuggestions([]);
      return;
    }

    let active = true;
    const timer = window.setTimeout(async () => {
      try {
        const users = await authService.searchUsers(query);
        if (!active) return;
        const memberIds = new Set(members.map((m) => m.user_id));
        setSuggestions(users.filter((u) => !memberIds.has(u.id)));
      } catch {
        if (active) setSuggestions([]);
      }
    }, 250);

    return () => {
      active = false;
      window.clearTimeout(timer);
    };
  }, [emailInput, isOwner, members]);

  const handleAddMember = async (e) => {
    e.preventDefault();
    setError("");
    const email = emailInput.trim();
    if (!isValidEmail(email)) {
      setError("Please enter a valid user email address");
      return;
    }

    setAdding(true);
    try {
      await memberService.addMember(projectId, { email });
      setEmailInput("");
      setSuggestions([]);
      showToast("Member added to project", "success");
      await loadMembers();
      onMembersChanged?.();
    } catch (err) {
      setError(err.message || "Unable to add member");
    } finally {
      setAdding(false);
    }
  };

  const handleConfirmRemove = async () => {
    if (!memberToRemove) return;
    setRemoving(true);
    setError("");
    try {
      await memberService.removeMember(projectId, memberToRemove.user_id);
      showToast(`${memberToRemove.user.name} removed from project`, "info");
      setMemberToRemove(null);
      await loadMembers();
      onMembersChanged?.();
    } catch (err) {
      setError(err.message || "Unable to remove member");
      setMemberToRemove(null);
    } finally {
      setRemoving(false);
    }
  };

  if (loading) return <Spinner label="Loading members..." />;

  return (
    <div className="space-y-4">
      <ErrorAlert message={error} onDismiss={() => setError("")} />

      {isOwner && (
        <form onSubmit={handleAddMember} className="relative flex flex-col gap-3 sm:flex-row sm:items-end">
          <div className="flex-1">
            <FormInput
              id="add-member-email"
              label="Add Project Member by Email"
              type="email"
              placeholder="colleague@example.com"
              value={emailInput}
              onChange={(e) => setEmailInput(e.target.value)}
            />
            {suggestions.length > 0 && (
              <ul className="absolute z-20 mt-1 max-h-44 w-full max-w-md overflow-y-auto rounded-lg border border-slate-200 bg-white shadow-lg">
                {suggestions.map((candidate) => (
                  <li key={candidate.id}>
                    <button
                      type="button"
                      onClick={() => {
                        setEmailInput(candidate.email);
                        setSuggestions([]);
                      }}
                      className="flex w-full items-center justify-between px-3 py-2 text-left text-sm hover:bg-indigo-50"
                    >
                      <span className="font-medium text-slate-900">{candidate.name}</span>
                      <span className="text-xs text-slate-500">{candidate.email}</span>
                    </button>
                  </li>
                ))}
              </ul>
            )}
          </div>
          <Button type="submit" loading={adding}>
            Add Member
          </Button>
        </form>
      )}

      <div className="overflow-hidden rounded-xl border border-slate-200 bg-white">
        <table className="min-w-full divide-y divide-slate-200 text-sm">
          <thead className="bg-slate-50 text-left text-xs font-semibold uppercase tracking-wider text-slate-500">
            <tr>
              <th className="px-4 py-3">Member</th>
              <th className="px-4 py-3">Status</th>
              <th className="px-4 py-3 hidden sm:table-cell">Joined</th>
              {isOwner && <th className="px-4 py-3 text-right">Action</th>}
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100">
            {members.map((member) => (
              <tr key={member.id} className="hover:bg-slate-50">
                <td className="px-4 py-3">
                  <p className="font-medium text-slate-900">{member.user.name}</p>
                  <p className="text-xs text-slate-500">{member.user.email}</p>
                </td>
                <td className="px-4 py-3">
                  {member.is_owner ? (
                    <Badge tone="indigo">Owner</Badge>
                  ) : (
                    <Badge tone="slate">Member</Badge>
                  )}
                </td>
                <td className="hidden px-4 py-3 text-xs text-slate-500 sm:table-cell">
                  {formatDate(member.joined_at)}
                </td>
                {isOwner && (
                  <td className="px-4 py-3 text-right">
                    {member.is_owner ? (
                      <span className="text-xs text-slate-400">Owner</span>
                    ) : (
                      <Button
                        size="sm"
                        variant="danger"
                        onClick={() => setMemberToRemove(member)}
                      >
                        Remove
                      </Button>
                    )}
                  </td>
                )}
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <ConfirmDialog
        isOpen={Boolean(memberToRemove)}
        onClose={() => setMemberToRemove(null)}
        onConfirm={handleConfirmRemove}
        loading={removing}
        title="Remove Project Member"
        confirmLabel="Remove Member"
        message={
          memberToRemove
            ? `Remove ${memberToRemove.user.name} from this project? Any tasks currently assigned to them in this project will be unassigned.`
            : ""
        }
      />
    </div>
  );
}
