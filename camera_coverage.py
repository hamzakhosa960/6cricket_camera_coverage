def rectangles_overlap(r1, r2):
    """Check if two ranges overlap."""
    return r1[1] >= r2[0] and r1[0] <= r2[1]


def check_camera_coverage(target_distance_range, target_light_range, hardware_cameras):
    """
    Check if hardware cameras fully cover the target rectangle.
    """
    # Input validation
    try:
        target_d_min, target_d_max = target_distance_range
        target_l_min, target_l_max = target_light_range
    except (TypeError, ValueError):
        raise TypeError("Invalid target range format")
    
    if not isinstance(hardware_cameras, list):
        raise TypeError("hardware_cameras must be a list")
    
    if target_d_min > target_d_max or target_l_min > target_l_max:
        raise ValueError("Invalid target range: min cannot be greater than max")
    
    if not hardware_cameras:
        return False
    
    for i, cam in enumerate(hardware_cameras):
        if not isinstance(cam, dict):
            raise TypeError(f"Camera {i} must be a dictionary")
        if 'distance_range' not in cam or 'light_range' not in cam:
            raise ValueError(f"Camera {i} missing required keys")


    # Step 1: Filter cameras that overlap with target and clip them to target bounds
    relevant_cameras = []
    for cam in hardware_cameras:
        d_min, d_max = cam['distance_range']
        l_min, l_max = cam['light_range']
        
        # Check if this camera overlaps with target at all
        if rectangles_overlap((d_min, d_max), (target_d_min, target_d_max)) and \
        rectangles_overlap((l_min, l_max), (target_l_min, target_l_max)):
            # Keep only the part of camera that's inside target
            relevant_cameras.append({
                'distance_range': (max(d_min, target_d_min), min(d_max, target_d_max)),
                'light_range': (max(l_min, target_l_min), min(l_max, target_l_max))
            })
    
    if not relevant_cameras:
        return False

    # Step 2: Collect all light level boundaries (where cameras start/end vertically)
    light_events = set([target_l_min, target_l_max])
    for cam in relevant_cameras:
        light_events.add(cam['light_range'][0])
        light_events.add(cam['light_range'][1])
    light_events = sorted(light_events)
    
    # Step 3: Check each horizontal slice between consecutive light boundaries
    for i in range(len(light_events) - 1):
        slice_light_min = light_events[i]
        slice_light_max = light_events[i + 1]
        
        # Find cameras that fully span this light slice
        distance_intervals = [cam['distance_range'] for cam in relevant_cameras 
                            if cam['light_range'][0] <= slice_light_min and cam['light_range'][1] >= slice_light_max]
        
        # Check if distance is fully covered in this slice (1D problem)
        if not intervals_cover_range(distance_intervals, target_d_min, target_d_max):
            return False
    
    return True


def intervals_cover_range(intervals, range_min, range_max):
    if not intervals:
        return False
    
    intervals = sorted(intervals)
    current_coverage = range_min
    max_reach = range_min
    
    for start, end in intervals:
        if start > current_coverage:
            return False
        max_reach = max(max_reach, end)
        if max_reach >= range_max:
            return True
        current_coverage = max_reach
    
    return max_reach >= range_max



if __name__ == "__main__":
    target_d = (0, 100)
    target_l = (0, 100)
    
    # Test 1: Two cameras side by side (should pass)
    cameras = [
        {'distance_range': (0, 50), 'light_range': (0, 100)},
        {'distance_range': (50, 100), 'light_range': (0, 100)}
    ]
    print(f"Test 1 - Adjacent cameras: {check_camera_coverage(target_d, target_l, cameras)}")
    
    # Test 2: Gap in coverage (should fail)
    cameras2 = [
        {'distance_range': (0, 40), 'light_range': (0, 100)},
        {'distance_range': (60, 100), 'light_range': (0, 100)}
    ]
    print(f"Test 2 - Gap in coverage: {check_camera_coverage(target_d, target_l, cameras2)}")
    
    # Test 3: Four overlapping cameras forming 2x2 grid (should pass)
    cameras3 = [
        {'distance_range': (0, 60), 'light_range': (0, 60)},
        {'distance_range': (40, 100), 'light_range': (0, 60)},
        {'distance_range': (0, 60), 'light_range': (40, 100)},
        {'distance_range': (40, 100), 'light_range': (40, 100)}
    ]
    print(f"Test 3 - Overlapping grid: {check_camera_coverage(target_d, target_l, cameras3)}")
    
    # Test 5: Single camera covers all (should pass)
    cameras5 = [{'distance_range': (0, 100), 'light_range': (0, 100)}]
    print(f"Test 5 - Single camera: {check_camera_coverage(target_d, target_l, cameras5)}")
    
    # Test 6: No cameras (should fail)
    print(f"Test 6 - No cameras: {check_camera_coverage(target_d, target_l, [])}")
