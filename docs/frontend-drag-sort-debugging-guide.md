# Frontend Drag-and-Drop Sorting Debugging Guide

## Problem Confirmation

Through backend diagnostics, we confirmed the following:
- Backend API is fully functional
- All API endpoints respond correctly
- Database data is correct
- Frontend is NOT making API requests (no records in backend logs)

## Problem Location

**The problem is in the frontend!** The frontend's drag-and-drop sorting feature is not correctly triggering API calls.

## Frontend Debugging Steps

### 1. Open Browser Developer Tools

1. Open the project detail page in the browser
2. Press `F12` or right-click -> "Inspect" to open developer tools
3. Switch to the **Network** tab
4. Make sure network recording is active (red record button should be enabled)

### 2. Check If Drag Triggers

1. Try dragging clips in the collection
2. Observe the **Network** tab for new API requests
3. If no API requests appear, the drag event is not being handled correctly

### 3. Check JavaScript Errors

1. Switch to the **Console** tab
2. Try the drag-and-drop sorting operation
3. Check for any red error messages
4. Record error messages for further diagnosis

### 4. Check Component Rendering

1. Inspect the collection component in the **Elements** tab
2. Confirm that drag-related event handlers are correctly bound
3. Verify the component's props and state are correct

## Possible Causes

### 1. Drag Library Issues

**Symptoms**: Drag operation has no effect, no visual feedback
**Check**:
- Confirm which drag library is being used (e.g., react-dnd, @dnd-kit, etc.)
- Check drag library version compatibility
- Verify drag library configuration is correct

### 2. Event Handler Not Bound

**Symptoms**: Can drag but callback is not triggered
**Check**:
- Check if `onReorderClips` and other callback functions are correctly passed
- Confirm the component's props are correctly received

### 3. State Management Issues

**Symptoms**: State doesn't update after dragging
**Check**:
- Check if the `reorderCollectionClips` method in the store is being called
- Add `console.log` at the beginning of the method to confirm execution

### 4. API Call Intercepted

**Symptoms**: Frontend code executes but API request is not sent
**Check**:
- Check axios configuration
- Check if request interceptors have issues
- Confirm network connection is working

## Specific Debugging Code

### Add Debug Logs in CollectionPreviewModal.tsx

```typescript
const handleReorderClips = async (newClipIds: string[]) => {
  console.log('handleReorderClips called with:', newClipIds)

  try {
    console.log('Calling onReorderClips...')
    await onReorderClips?.(collection.id, newClipIds)
    console.log('onReorderClips completed successfully')

    message.success('Collection order updated')
  } catch (error) {
    console.error('onReorderClips failed:', error)
    message.error('Failed to update collection order')
  }
}
```

### Add Debug Logs in useProjectStore.ts

```typescript
reorderCollectionClips: async (projectId: string, collectionId: string, newClipIds: string[]) => {
  console.log('reorderCollectionClips called:', { projectId, collectionId, newClipIds })

  // ... existing code ...

  try {
    console.log('Calling projectApi.reorderCollectionClips...')
    await projectApi.reorderCollectionClips(projectId, collectionId, newClipIds)
    console.log('API call successful')
  } catch (error) {
    console.error('API call failed:', error)
    // ... error handling ...
  }
}
```

### Add Debug Logs in api.ts

```typescript
reorderCollectionClips: (projectId: string, collectionId: string, clipIds: string[]): Promise<Collection> => {
  console.log('API call: reorderCollectionClips', { projectId, collectionId, clipIds })

  const url = `/projects/${projectId}/collections/${collectionId}/reorder`
  console.log('Request URL:', url)
  console.log('Request data:', clipIds)

  return api.patch(url, clipIds)
}
```

## Quick Test Method

Test the API call directly in the browser console:

```javascript
// 1. Test store method
window.useProjectStore.getState().reorderCollectionClips(
  '86f9aa12-2f35-4618-b265-74b3d9a4cf2d',
  '5e5dafc8-f29a-4705-8e87-b2bb06f2a5de',
  ['3d0bb0b6-dd8d-4105-9219-b1bce74c7b4a', '678a8c4b-16ac-4893-a8d9-1b28c3bb4c81']
)

// 2. Test API call directly
fetch('http://localhost:8000/api/v1/projects/86f9aa12-2f35-4618-b265-74b3d9a4cf2d/collections/5e5dafc8-f29a-4705-8e87-b2bb06f2a5de/reorder', {
  method: 'PATCH',
  headers: {
    'Content-Type': 'application/json'
  },
  body: JSON.stringify(['678a8c4b-16ac-4893-a8d9-1b28c3bb4c81', '3d0bb0b6-dd8d-4105-9219-b1bce74c7b4a'])
}).then(r => r.json()).then(console.log)
```

## Expected Results

If everything is working correctly, you should see:

1. **Network tab**: A PATCH request to `/projects/.../collections/.../reorder`
2. **Console tab**: Related debug log output
3. **Response**: `{"message": "Collection clips reordered successfully", "clip_ids": [...]}`
4. **UI update**: The clip order in the collection updates immediately

## Next Steps

1. Follow the debugging steps above
2. Record any errors found
3. Locate the specific problem based on error messages
4. Fix the frontend code issues

## Contact Support

If this guide doesn't resolve the issue, please provide:
- Browser console error messages
- Network tab request recording screenshots
- Specific operation steps description
