#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "FarmInteractPrompt.generated.h"

class UTextBlock;

UCLASS()
class DREAMFARM_API UFarmInteractPrompt : public UUserWidget
{
	GENERATED_BODY()
public:
	void SetPrompt(const FText& Text);
protected:
	virtual TSharedRef<SWidget> RebuildWidget() override;
private:
	UPROPERTY(Transient)
	TObjectPtr<UTextBlock> Label;
};
