/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   monitor.c                                          :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: faribeir <faribeir@student.42porto.com>    +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/30 13:30:24 by faribeir          #+#    #+#             */
/*   Updated: 2026/12/30 13:30:26 by faribeir         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "codexion.h"

static void	announce_burnout(t_coder *coder)
{
	t_sim	*sim;

	sim = coder->sim;
	pthread_mutex_lock(&sim->log_mutex);
	ft_set_stop(sim);
	printf("%ld %d burned out\n", ft_now_ms() - sim->start_time, coder->id);
	pthread_mutex_unlock(&sim->log_mutex);
}

static int	check_burnout(t_coder *coder)
{
	int	burned;

	pthread_mutex_lock(&coder->state_mutex);
	burned = (ft_now_ms() - coder->last_compile_start
			>= coder->sim->params.time_to_burnout);
	if (burned)
		announce_burnout(coder);
	pthread_mutex_unlock(&coder->state_mutex);
	return (burned);
}

static int	is_done(t_coder *coder)
{
	int	done;

	pthread_mutex_lock(&coder->state_mutex);
	done = (coder->compiles_done
			>= coder->sim->params.number_of_compiles_required);
	pthread_mutex_unlock(&coder->state_mutex);
	return (done);
}

static int	check_coders(t_sim *sim)
{
	long	i;
	long	finished;

	i = 0;
	finished = 0;
	while (i < sim->params.number_of_coders)
	{
		finished += is_done(&sim->coders[i]);
		i++;
	}
	if (finished == sim->params.number_of_coders)
	{
		ft_set_stop(sim);
		return (1);
	}
	i = 0;
	while (i < sim->params.number_of_coders)
	{
		if (check_burnout(&sim->coders[i]))
			return (1);
		i++;
	}
	return (0);
}

void	*ft_monitor_routine(void *arg)
{
	t_sim	*sim;

	sim = arg;
	while (!check_coders(sim))
		usleep(500);
	return (NULL);
}
