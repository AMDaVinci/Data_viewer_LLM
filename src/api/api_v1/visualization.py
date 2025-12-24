import json
import os
from typing import Annotated, Any, Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from src import crud, schemas
from src.auth.auth import get_current_active_user
from src.config import settings
from src.models.database import db_model
from src.services.file_processor import FileProcessor
from src.services.visualization import VisualizationService

router = APIRouter(prefix=settings.api.v1.visualization, tags=["File Visualization"])

file_processor = FileProcessor()
viz_service = VisualizationService()


@router.post("/", response_model=schemas.visualizations.VisualizationResponse)
async def create_visualization(
    viz_request: schemas.visualizations.VisualizationCreate,
    session: Annotated[AsyncSession, Depends(db_model.session_dependency)],
    current_user: schemas.users.UserResponse = Depends(get_current_active_user),
):
    """Create visualization for uploaded file"""
    # Get file from database
    db_file = await crud.files.get_file(session, viz_request.file_id, current_user.id)
    if not db_file:
        raise HTTPException(status_code=404, detail="File not found")

    try:
        # Read file
        df = file_processor.read_file(db_file.file_path, db_file.file_type)

        # Create plot
        config_dict = viz_request.config.model_dump()
        fig, plot_info = viz_service.create_plot(
            df, config_dict["plot_type"], config_dict
        )

        # Generate filename and save plot
        filename = viz_service.generate_plot_filename(
            current_user.id, config_dict["plot_type"]
        )
        plot_path = viz_service.save_plot(fig, filename)

        # Save to database
        plot_config_json = json.dumps(config_dict)
        db_viz = await crud.visualizations.create_visualization(
            session=session,
            file_id=viz_request.file_id,
            user_id=current_user.id,
            plot_type=config_dict["plot_type"],
            plot_path=plot_path,
            plot_config=plot_config_json,
        )

        # Generate URL for the plot
        plot_url = f"/static/plots/{filename}"

        return schemas.visualizations.VisualizationResponse(
            id=db_viz.id,
            file_id=db_viz.file_id,
            plot_type=db_viz.plot_type,
            plot_url=plot_url,
            created_at=db_viz.created_at,
        )

    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Error creating visualization: {str(e)}"
        )


@router.post("/preview")
async def preview_visualization(
    viz_request: schemas.visualizations.VisualizationCreate,
    session: Annotated[AsyncSession, Depends(db_model.session_dependency)],
    current_user: schemas.users.UserResponse = Depends(get_current_active_user),
):
    """Preview visualization without saving"""
    # Get file from database
    db_file = await crud.files.get_file(session, viz_request.file_id, current_user.id)
    if not db_file:
        raise HTTPException(status_code=404, detail="File not found")

    try:
        # Read file
        df = file_processor.read_file(db_file.file_path, db_file.file_type)

        # Create plot and convert to base64
        config_dict = viz_request.config.model_dump()
        fig, plot_info = viz_service.create_plot(
            df, config_dict["plot_type"], config_dict
        )

        # Convert to base64 for preview
        plot_base64 = viz_service.plot_to_base64(fig)

        return {
            "plot_base64": plot_base64,
            "plot_info": plot_info,
            "config": config_dict,
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error creating preview: {str(e)}")


@router.post("/multiple")
async def create_multiple_visualizations(
    plots_config: List[Dict[str, Any]],
    file_id: int,
    session: Annotated[AsyncSession, Depends(db_model.session_dependency)],
    current_user: schemas.users.UserResponse = Depends(get_current_active_user),
):
    """Create multiple visualizations at once"""
    # Get file from database
    db_file = await crud.files.get_file(session, file_id, current_user.id)
    if not db_file:
        raise HTTPException(status_code=404, detail="File not found")

    try:
        # Read file
        df = file_processor.read_file(db_file.file_path, db_file.file_type)

        # Generate multiple plots
        result = viz_service.generate_multiple_plots(df, plots_config)

        # Save successful plots to database
        for plot_result in result["plots"]:
            if plot_result["success"]:
                # Generate filename and save plot
                filename = viz_service.generate_plot_filename(
                    current_user.id, plot_result["plot_type"]
                )

                # Convert base64 back to image and save
                plot_data = plot_result["plot_base64"].split(",")[1]
                import base64

                image_data = base64.b64decode(plot_data)
                plot_path = str(os.path.join(settings.directories.plot_dir, filename))

                with open(plot_path, "wb") as f:
                    f.write(image_data)

                # Save to database
                plot_config_json = json.dumps(plot_result["config"])
                await crud.visualizations.create_visualization(
                    session=session,
                    file_id=file_id,
                    user_id=current_user.id,
                    plot_type=plot_result["plot_type"],
                    plot_path=plot_path,
                    plot_config=plot_config_json,
                )

        return result

    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Error creating visualizations: {str(e)}"
        )


@router.get("/summary/{file_id}")
async def get_data_summary(
    file_id: int,
    session: Annotated[AsyncSession, Depends(db_model.session_dependency)],
    current_user: schemas.users.UserResponse = Depends(get_current_active_user),
):
    """Get data summary and visualization recommendations"""
    # Get file from database
    db_file = await crud.files.get_file(session, file_id, current_user.id)
    if not db_file:
        raise HTTPException(status_code=404, detail="File not found")

    try:
        # Read file
        df = file_processor.read_file(db_file.file_path, db_file.file_type)

        # Get data summary and recommendations
        summary = viz_service.get_data_summary(df)

        return {
            "file_info": {
                "filename": db_file.original_filename,
                "rows": len(df),
                "columns": len(df.columns),
            },
            "summary": summary,
        }

    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Error getting data summary: {str(e)}"
        )


@router.get(
    "/history", response_model=List[schemas.visualizations.VisualizationResponse]
)
async def get_visualization_history(
    session: Annotated[AsyncSession, Depends(db_model.session_dependency)],
    file_id: Optional[int] = None,
    skip: int = 0,
    limit: int = 50,
    current_user: schemas.users.UserResponse = Depends(get_current_active_user),
):
    """Get visualization history"""
    visualizations = await crud.visualizations.get_user_visualizations(
        session, current_user.id, file_id=file_id, skip=skip, limit=limit
    )

    # Convert to response model
    result = []
    for viz in visualizations:
        filename = os.path.basename(viz.plot_path)
        plot_url = f"/static/plots/{filename}"

        result.append(
            schemas.visualizations.VisualizationResponse(
                id=viz.id,
                file_id=viz.file_id,
                plot_type=viz.plot_type,
                plot_url=plot_url,
                created_at=viz.created_at,
            )
        )

    return result


@router.get("/types")
async def get_available_plot_types():
    """Get available plot types"""
    return {
        "available_plot_types": viz_service.available_plot_types,
        "plot_type_descriptions": {
            "scatter": "Scatter plot for comparing two numeric variables",
            "line": "Line plot for time series or sequential data",
            "bar": "Bar plot for categorical data comparison",
            "histogram": "Histogram for distribution of numeric data",
            "box": "Box plot for statistical distribution",
            "violin": "Violin plot for distribution density",
            "heatmap": "Heatmap for correlation matrix",
            "pairplot": "Pair plot for multiple variable relationships",
            "correlation": "Correlation heatmap",
        },
    }
