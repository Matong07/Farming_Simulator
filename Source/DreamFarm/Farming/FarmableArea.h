#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "FarmableArea.generated.h"

class UBoxComponent;

/** Editor-placeable volume defining where ground placement is allowed. */
UCLASS()
class DREAMFARM_API AFarmableArea : public AActor
{
	GENERATED_BODY()

public:
	AFarmableArea();

	bool ContainsWorldPoint(const FVector& Point) const;

protected:
	UPROPERTY(VisibleAnywhere, Category = "Farming")
	TObjectPtr<UBoxComponent> AreaBounds;

	UPROPERTY(EditAnywhere, Category = "Farming")
	bool bEnabled = true;
};
