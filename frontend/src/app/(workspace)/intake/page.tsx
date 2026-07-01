"use client";

import { useWorkspace } from "@/modules/workspace/WorkspaceContext";
import { IntakeStep } from "@/modules/workspace/steps/IntakeStep";

export default function IntakePage() {
  const workspace = useWorkspace();
  return (
    <IntakeStep
      selectedDomain={workspace.selectedDomain}
      selectedDomainId={workspace.selectedDomainId}
      formTemplate={workspace.formTemplate}
      formValues={workspace.formValues}
      inputText={workspace.inputText}
      mockCases={workspace.mockCases}
      loading={workspace.loadingCase}
      onInputTextChange={workspace.setInputText}
      onFormValueChange={(name, value) =>
        workspace.setFormValues((current) => ({ ...current, [name]: value }))
      }
      onSubmit={workspace.submitCase}
    />
  );
}
