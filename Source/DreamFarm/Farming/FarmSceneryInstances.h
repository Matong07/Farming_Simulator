#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "FarmSceneryInstances.generated.h"

class UHierarchicalInstancedStaticMeshComponent;
class UStaticMesh;
class UMaterialInterface;

/** Editor-authored scenery grouped into instances. Transforms are local to the actor. */
UCLASS()
class DREAMFARM_API AFarmSceneryInstances : public AActor
{
	GENERATED_BODY()
public:
	AFarmSceneryInstances();
	virtual void OnConstruction(const FTransform& Transform) override;
	UFUNCTION(BlueprintCallable, CallInEditor, Category = "Scenery")
	void RebuildInstances();
protected:
	UPROPERTY(VisibleAnywhere, Category = "Scenery")
	TObjectPtr<UHierarchicalInstancedStaticMeshComponent> InstancesComponent;
	UPROPERTY(VisibleAnywhere, Category = "Scenery")
	TObjectPtr<UHierarchicalInstancedStaticMeshComponent> CollisionBoxes;
	UPROPERTY(EditAnywhere, Category = "Scenery")
	TObjectPtr<UStaticMesh> Mesh;
	UPROPERTY(EditAnywhere, Category = "Scenery")
	TObjectPtr<UMaterialInterface> Material;
	UPROPERTY(EditAnywhere, Category = "Scenery")
	TArray<FTransform> Instances;
	UPROPERTY(EditAnywhere, Category = "Scenery")
	bool bBlockPlayers = false;
};
